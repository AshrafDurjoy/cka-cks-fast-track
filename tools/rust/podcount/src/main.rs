//! podcount: kubectl get pods -A --no-headers | podcount
use std::io::{self, Read};

fn main() {
    let mut input = String::new();
    if let Err(e) = io::stdin().read_to_string(&mut input) {
        eprintln!("podcount: cannot read stdin: {e}");
        std::process::exit(2);
    }
    let s = podcount::summarise(&input);
    println!("{:<20} {:>5}", "STATUS", "PODS");
    for (k, v) in &s.by_status {
        println!("{k:<20} {v:>5}");
    }
    println!();
    println!("{:<20} {:>5}", "NAMESPACE", "PODS");
    for (k, v) in &s.by_namespace {
        println!("{k:<20} {v:>5}");
    }
    if !s.not_ready.is_empty() {
        println!("\nNOT READY ({})", s.not_ready.len());
        for p in &s.not_ready {
            println!("  {p}");
        }
    }
    if s.skipped_lines > 0 {
        eprintln!("podcount: skipped {} lines that did not parse", s.skipped_lines);
    }
    std::process::exit(if s.not_ready.is_empty() { 0 } else { 1 });
}
