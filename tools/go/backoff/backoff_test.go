package backoff

// Tests written before backoff.go. Status: run with go test on the build laptop.

import (
	"context"
	"net/http"
	"net/http/httptest"
	"sync/atomic"
	"testing"
	"time"
)

func fastPolicy() Policy {
	return Policy{Base: time.Millisecond, Max: 20 * time.Millisecond, MaxAttempts: 5, MaxRetryAfter: 50 * time.Millisecond, Jitter: func(d time.Duration) time.Duration { return d }}
}

func server(t *testing.T, codes ...int) (*httptest.Server, *int32) {
	var n int32
	s := httptest.NewServer(http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		i := atomic.AddInt32(&n, 1) - 1
		code := codes[len(codes)-1]
		if int(i) < len(codes) {
			code = codes[i]
		}
		if code == 429 {
			w.Header().Set("Retry-After", "0")
		}
		w.WriteHeader(code)
	}))
	t.Cleanup(s.Close)
	return s, &n
}

func TestRetriesThen200(t *testing.T) {
	s, n := server(t, 429, 429, 200)
	resp, err := Do(context.Background(), s.Client(), func() (*http.Request, error) { return http.NewRequest("GET", s.URL, nil) }, fastPolicy())
	if err != nil || resp.StatusCode != 200 {
		t.Fatalf("want 200, got %v %v", resp, err)
	}
	resp.Body.Close()
	if *n != 3 {
		t.Fatalf("want 3 calls, got %d", *n)
	}
}

func TestDoesNotRetryClientErrors(t *testing.T) {
	s, n := server(t, 403)
	resp, err := Do(context.Background(), s.Client(), func() (*http.Request, error) { return http.NewRequest("GET", s.URL, nil) }, fastPolicy())
	if err != nil || resp.StatusCode != 403 || *n != 1 {
		t.Fatalf("403 must return at once: %v %v calls=%d", resp, err, *n)
	}
	resp.Body.Close()
}

func TestGivesUpAfterMaxAttempts(t *testing.T) {
	s, n := server(t, 503)
	_, err := Do(context.Background(), s.Client(), func() (*http.Request, error) { return http.NewRequest("GET", s.URL, nil) }, fastPolicy())
	if err == nil || *n != 5 {
		t.Fatalf("want error after 5 calls, got err=%v calls=%d", err, *n)
	}
}

func TestContextCancelStops(t *testing.T) {
	s, _ := server(t, 503)
	ctx, cancel := context.WithCancel(context.Background())
	p := fastPolicy()
	p.Base, p.Max = time.Second, time.Second
	go func() { time.Sleep(20 * time.Millisecond); cancel() }()
	start := time.Now()
	_, err := Do(ctx, s.Client(), func() (*http.Request, error) { return http.NewRequest("GET", s.URL, nil) }, p)
	if err == nil || time.Since(start) > 500*time.Millisecond {
		t.Fatalf("cancel must stop the wait: err=%v after %v", err, time.Since(start))
	}
}

func TestWaitHonoursRetryAfterButCapsIt(t *testing.T) {
	p := fastPolicy()
	h := http.Header{}
	h.Set("Retry-After", "1") // 1 s asked, capped to MaxRetryAfter
	if got := p.wait(0, &http.Response{StatusCode: 429, Header: h}); got != p.MaxRetryAfter {
		t.Fatalf("want cap %v, got %v", p.MaxRetryAfter, got)
	}
	if got := p.wait(3, &http.Response{StatusCode: 503, Header: http.Header{}}); got != 8*time.Millisecond {
		t.Fatalf("want base x 2^3 = 8ms, got %v", got)
	}
	if got := p.wait(10, &http.Response{StatusCode: 503, Header: http.Header{}}); got != p.Max {
		t.Fatalf("want max %v, got %v", p.Max, got)
	}
}

func TestPerformanceTenThousandDecisions(t *testing.T) {
	p := DefaultPolicy()
	r := &http.Response{StatusCode: 503, Header: http.Header{}}
	start := time.Now()
	for i := 0; i < 10000; i++ {
		_ = Retryable(r.StatusCode)
		_ = p.wait(i%8, r)
	}
	if time.Since(start) > time.Second {
		t.Fatalf("10k decisions took %v", time.Since(start))
	}
}
