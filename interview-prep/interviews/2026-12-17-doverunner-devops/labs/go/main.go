// healthcheck: check several URLs concurrently, print status and latency, exit 1 if any is unhealthy.
//
//	go run . https://example.com/healthz https://api.example.com/ready
package main

import (
	"context"
	"fmt"
	"net/http"
	"os"
	"sync"
	"time"
)

// result is what each goroutine sends back.
type result struct {
	url     string
	status  int
	latency time.Duration
	err     error
}

func check(ctx context.Context, client *http.Client, url string) result {
	start := time.Now()
	req, err := http.NewRequestWithContext(ctx, http.MethodGet, url, nil)
	if err != nil {
		return result{url: url, err: err}
	}
	resp, err := client.Do(req)
	if err != nil {
		return result{url: url, err: err, latency: time.Since(start)}
	}
	defer resp.Body.Close() // always close the body, or connections leak
	return result{url: url, status: resp.StatusCode, latency: time.Since(start)}
}

func main() {
	urls := os.Args[1:]
	if len(urls) == 0 {
		fmt.Fprintln(os.Stderr, "usage: healthcheck URL...")
		os.Exit(2)
	}

	client := &http.Client{Timeout: 5 * time.Second}
	ctx, cancel := context.WithTimeout(context.Background(), 10*time.Second)
	defer cancel()

	results := make(chan result, len(urls)) // buffered: goroutines never block on send
	var wg sync.WaitGroup
	for _, u := range urls {
		wg.Add(1)
		go func(u string) { // one goroutine per URL: all checks run at the same time
			defer wg.Done()
			results <- check(ctx, client, u)
		}(u)
	}
	wg.Wait()
	close(results)

	failed := false
	for r := range results {
		switch {
		case r.err != nil:
			failed = true
			fmt.Printf("FAIL  %-40s error: %v\n", r.url, r.err)
		case r.status != http.StatusOK:
			failed = true
			fmt.Printf("FAIL  %-40s HTTP %d (%v)\n", r.url, r.status, r.latency.Round(time.Millisecond))
		default:
			fmt.Printf("OK    %-40s HTTP %d (%v)\n", r.url, r.status, r.latency.Round(time.Millisecond))
		}
	}
	if failed {
		os.Exit(1)
	}
}
