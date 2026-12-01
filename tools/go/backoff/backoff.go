// Package backoff retries HTTP calls the way a polite Kubernetes client should: on 429 (API Priority
// and Fairness rejected or queued too long) and 5xx, honour Retry-After up to a cap, otherwise back off
// exponentially with full jitter, stop on context cancel, and never retry 4xx client errors.
// client-go does this for you; this package shows the rule for interviews and for non-Go tools.
// Status: tested with go test on the build laptop.
package backoff

import (
	"context"
	"fmt"
	"math/rand"
	"net/http"
	"strconv"
	"time"
)

// Policy controls retries. Jitter maps a computed wait to the actual wait (full jitter by default).
type Policy struct {
	Base, Max, MaxRetryAfter time.Duration
	MaxAttempts              int
	Jitter                   func(time.Duration) time.Duration
}

// DefaultPolicy: 200ms base, 30s cap, 6 attempts, Retry-After capped at 60s, full jitter.
func DefaultPolicy() Policy {
	return Policy{Base: 200 * time.Millisecond, Max: 30 * time.Second, MaxAttempts: 6, MaxRetryAfter: time.Minute,
		Jitter: func(d time.Duration) time.Duration {
			if d <= 0 {
				return 0
			}
			return time.Duration(rand.Int63n(int64(d) + 1))
		}}
}

// Retryable reports whether a status code is worth retrying.
func Retryable(code int) bool {
	return code == http.StatusTooManyRequests || code == http.StatusServiceUnavailable ||
		code == http.StatusBadGateway || code == http.StatusGatewayTimeout || code == http.StatusInternalServerError
}

func (p Policy) wait(attempt int, resp *http.Response) time.Duration {
	if resp != nil {
		if s := resp.Header.Get("Retry-After"); s != "" {
			if secs, err := strconv.Atoi(s); err == nil && secs >= 0 {
				d := time.Duration(secs) * time.Second
				if d > p.MaxRetryAfter {
					d = p.MaxRetryAfter
				}
				return d
			}
		}
	}
	d := p.Base << uint(attempt)
	if d > p.Max || d <= 0 {
		d = p.Max
	}
	return p.Jitter(d)
}

// Do sends the request built by newReq until it gets a non-retryable answer, runs out of attempts, or
// ctx ends. newReq is called per attempt because a request body can only be read once.
func Do(ctx context.Context, c *http.Client, newReq func() (*http.Request, error), p Policy) (*http.Response, error) {
	var lastErr error
	for attempt := 0; attempt < p.MaxAttempts; attempt++ {
		req, err := newReq()
		if err != nil {
			return nil, err
		}
		resp, err := c.Do(req.WithContext(ctx))
		if err == nil && !Retryable(resp.StatusCode) {
			return resp, nil
		}
		if err != nil {
			lastErr = err
		} else {
			lastErr = fmt.Errorf("status %d", resp.StatusCode)
		}
		d := p.wait(attempt, resp)
		if resp != nil {
			resp.Body.Close()
		}
		if attempt == p.MaxAttempts-1 {
			break
		}
		select {
		case <-ctx.Done():
			return nil, ctx.Err()
		case <-time.After(d):
		}
	}
	return nil, fmt.Errorf("gave up after %d attempts: %w", p.MaxAttempts, lastErr)
}
