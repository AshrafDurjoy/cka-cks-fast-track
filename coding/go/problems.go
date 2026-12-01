// Package problems is the Go practice set for M19: 8 problems, one idiom each. Status: not run.
// Practice: copy this file aside, delete the bodies, rebuild against problems_test.go with a stopwatch.
package problems

import (
	"container/list"
	"sort"
	"strings"
)

// TwoSum returns indices of two numbers that add to target. Map lookup, O(n).
func TwoSum(nums []int, target int) ([2]int, bool) {
	seen := map[int]int{}
	for i, n := range nums {
		if j, ok := seen[target-n]; ok {
			return [2]int{j, i}, true
		}
		seen[n] = i
	}
	return [2]int{}, false
}

// ValidBrackets reports whether brackets are balanced. Slice as a stack.
func ValidBrackets(s string) bool {
	pair := map[rune]rune{')': '(', ']': '[', '}': '{'}
	var stack []rune
	for _, r := range s {
		switch r {
		case '(', '[', '{':
			stack = append(stack, r)
		case ')', ']', '}':
			if len(stack) == 0 || stack[len(stack)-1] != pair[r] {
				return false
			}
			stack = stack[:len(stack)-1]
		}
	}
	return len(stack) == 0
}

// LongestUnique is the longest substring without repeats. Sliding window over bytes.
func LongestUnique(s string) int {
	last := map[byte]int{}
	best, start := 0, 0
	for i := 0; i < len(s); i++ {
		if j, ok := last[s[i]]; ok && j >= start {
			start = j + 1
		}
		last[s[i]] = i
		if i-start+1 > best {
			best = i - start + 1
		}
	}
	return best
}

// MergeIntervals merges overlapping [start, end] pairs. sort.Slice then sweep.
func MergeIntervals(in [][2]int) [][2]int {
	iv := append([][2]int(nil), in...)
	sort.Slice(iv, func(a, b int) bool { return iv[a][0] < iv[b][0] })
	var out [][2]int
	for _, x := range iv {
		if n := len(out); n > 0 && x[0] <= out[n-1][1] {
			if x[1] > out[n-1][1] {
				out[n-1][1] = x[1]
			}
			continue
		}
		out = append(out, x)
	}
	return out
}

// TopK returns the k most frequent words, ties broken alphabetically.
func TopK(words []string, k int) []string {
	count := map[string]int{}
	for _, w := range words {
		count[w]++
	}
	keys := make([]string, 0, len(count))
	for w := range count {
		keys = append(keys, w)
	}
	sort.Slice(keys, func(a, b int) bool {
		if count[keys[a]] != count[keys[b]] {
			return count[keys[a]] > count[keys[b]]
		}
		return keys[a] < keys[b]
	})
	if k < len(keys) {
		keys = keys[:k]
	}
	return keys
}

// ApplyOrder returns a dependency-first order (Kahn's algorithm), false on a cycle.
// Ready nodes are taken alphabetically so the output is deterministic.
func ApplyOrder(deps map[string][]string) ([]string, bool) {
	indeg := map[string]int{}
	users := map[string][]string{}
	for n, ds := range deps {
		if _, ok := indeg[n]; !ok {
			indeg[n] = 0
		}
		for _, d := range ds {
			indeg[n]++
			users[d] = append(users[d], n)
			if _, ok := indeg[d]; !ok {
				indeg[d] = 0
			}
		}
	}
	var ready, out []string
	for n, d := range indeg {
		if d == 0 {
			ready = append(ready, n)
		}
	}
	for len(ready) > 0 {
		sort.Strings(ready)
		n := ready[0]
		ready = ready[1:]
		out = append(out, n)
		for _, u := range users[n] {
			indeg[u]--
			if indeg[u] == 0 {
				ready = append(ready, u)
			}
		}
	}
	return out, len(out) == len(indeg)
}

// NotReady parses `kubectl get pods` text and returns pods whose READY counts differ, sorted.
func NotReady(text string) []string {
	var out []string
	for i, line := range strings.Split(strings.TrimSpace(text), "\n") {
		f := strings.Fields(line)
		if i == 0 || len(f) < 3 {
			continue
		}
		parts := strings.SplitN(f[1], "/", 2)
		if len(parts) == 2 && parts[0] != parts[1] {
			out = append(out, f[0])
		}
	}
	sort.Strings(out)
	return out
}

// LRU is a fixed-size cache: map for lookup, container/list for recency.
type LRU struct {
	cap   int
	order *list.List
	items map[string]*list.Element
}

type entry struct {
	key string
	val int
}

// NewLRU makes a cache holding at most capacity items.
func NewLRU(capacity int) *LRU {
	return &LRU{cap: capacity, order: list.New(), items: map[string]*list.Element{}}
}

// Get returns the value and marks it most recently used.
func (c *LRU) Get(key string) (int, bool) {
	el, ok := c.items[key]
	if !ok {
		return 0, false
	}
	c.order.MoveToFront(el)
	return el.Value.(*entry).val, true
}

// Put stores a value, evicting the least recently used item when full.
func (c *LRU) Put(key string, val int) {
	if el, ok := c.items[key]; ok {
		el.Value.(*entry).val = val
		c.order.MoveToFront(el)
		return
	}
	c.items[key] = c.order.PushFront(&entry{key, val})
	if c.order.Len() > c.cap {
		old := c.order.Back()
		c.order.Remove(old)
		delete(c.items, old.Value.(*entry).key)
	}
}
