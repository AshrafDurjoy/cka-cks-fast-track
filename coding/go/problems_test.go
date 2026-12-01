// Table tests for the Go set (M19). Written before problems.go. Status: not run.
// Run: cd coding/go && go test ./...
package problems

import (
	"reflect"
	"testing"
)

func TestTwoSum(t *testing.T) {
	cases := []struct {
		nums   []int
		target int
		want   [2]int
		ok     bool
	}{
		{[]int{2, 7, 11, 15}, 9, [2]int{0, 1}, true},
		{[]int{3, 2, 4}, 6, [2]int{1, 2}, true},
		{[]int{1, 2}, 7, [2]int{}, false},
	}
	for _, c := range cases {
		got, ok := TwoSum(c.nums, c.target)
		if ok != c.ok || got != c.want {
			t.Errorf("TwoSum(%v, %d) = %v, %v; want %v, %v", c.nums, c.target, got, ok, c.want, c.ok)
		}
	}
}

func TestValidBrackets(t *testing.T) {
	cases := map[string]bool{"()[]{}": true, "([)]": false, "": true, "{[]}": true, "((": false}
	for in, want := range cases {
		if got := ValidBrackets(in); got != want {
			t.Errorf("ValidBrackets(%q) = %v, want %v", in, got, want)
		}
	}
}

func TestLongestUnique(t *testing.T) {
	cases := map[string]int{"abcabcbb": 3, "bbbbb": 1, "pwwkew": 3, "": 0}
	for in, want := range cases {
		if got := LongestUnique(in); got != want {
			t.Errorf("LongestUnique(%q) = %d, want %d", in, got, want)
		}
	}
}

func TestMergeIntervals(t *testing.T) {
	got := MergeIntervals([][2]int{{8, 10}, {1, 3}, {2, 6}, {15, 18}})
	want := [][2]int{{1, 6}, {8, 10}, {15, 18}}
	if !reflect.DeepEqual(got, want) {
		t.Errorf("MergeIntervals = %v, want %v", got, want)
	}
}

func TestTopK(t *testing.T) {
	got := TopK([]string{"a", "b", "a", "c", "b", "a"}, 2)
	if !reflect.DeepEqual(got, []string{"a", "b"}) {
		t.Errorf("TopK = %v", got)
	}
}

func TestApplyOrder(t *testing.T) {
	deps := map[string][]string{"app": {"db", "config"}, "db": {"config"}, "config": nil}
	got, ok := ApplyOrder(deps)
	if !ok || !reflect.DeepEqual(got, []string{"config", "db", "app"}) {
		t.Errorf("ApplyOrder = %v, %v", got, ok)
	}
	if _, ok := ApplyOrder(map[string][]string{"a": {"b"}, "b": {"a"}}); ok {
		t.Error("ApplyOrder should report a cycle")
	}
}

func TestNotReady(t *testing.T) {
	in := "NAME READY STATUS\nweb-1 1/1 Running\nweb-2 0/1 CrashLoopBackOff\nbad line\ndb-0 1/2 Running\n"
	got := NotReady(in)
	if !reflect.DeepEqual(got, []string{"db-0", "web-2"}) {
		t.Errorf("NotReady = %v", got)
	}
}

func TestLRU(t *testing.T) {
	c := NewLRU(2)
	c.Put("a", 1)
	c.Put("b", 2)
	if v, ok := c.Get("a"); !ok || v != 1 {
		t.Fatalf("Get(a) = %d, %v", v, ok)
	}
	c.Put("c", 3)
	if _, ok := c.Get("b"); ok {
		t.Error("b should have been evicted")
	}
	if v, _ := c.Get("c"); v != 3 {
		t.Errorf("Get(c) = %d", v)
	}
}
