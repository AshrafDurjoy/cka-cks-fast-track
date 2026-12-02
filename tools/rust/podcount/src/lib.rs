//! Count pods by status and namespace from `kubectl get pods -A --no-headers` text.
//! Standard library only, so it builds and tests offline. Status: not run (toolchain broken on the build laptop).

use std::collections::BTreeMap;

/// One parsed line of `kubectl get pods -A --no-headers`.
#[derive(Debug, PartialEq)]
pub struct Pod {
    pub namespace: String,
    pub name: String,
    pub ready: u32,
    pub total: u32,
    pub status: String,
    pub restarts: u32,
}

/// Totals for a pod listing.
#[derive(Debug, Default, PartialEq)]
pub struct Summary {
    pub by_status: BTreeMap<String, u32>,
    pub by_namespace: BTreeMap<String, u32>,
    pub not_ready: Vec<String>,
    pub skipped_lines: u32,
}

/// Parse one line; `None` for blank or malformed lines.
pub fn parse_line(line: &str) -> Option<Pod> {
    let f: Vec<&str> = line.split_whitespace().collect();
    if f.len() < 5 {
        return None;
    }
    let (ready, total) = f[2].split_once('/')?;
    // RESTARTS can look like "3 (2m ago)"; the first token is the number.
    Some(Pod {
        namespace: f[0].to_string(),
        name: f[1].to_string(),
        ready: ready.parse().ok()?,
        total: total.parse().ok()?,
        status: f[3].to_string(),
        restarts: f[4].parse().ok()?,
    })
}

/// Summarise a whole listing.
pub fn summarise(text: &str) -> Summary {
    let mut s = Summary::default();
    for line in text.lines().filter(|l| !l.trim().is_empty()) {
        match parse_line(line) {
            Some(p) => {
                *s.by_status.entry(p.status.clone()).or_insert(0) += 1;
                *s.by_namespace.entry(p.namespace.clone()).or_insert(0) += 1;
                if p.ready < p.total && p.status != "Completed" {
                    s.not_ready.push(format!("{}/{}", p.namespace, p.name));
                }
            }
            None => s.skipped_lines += 1,
        }
    }
    s.not_ready.sort();
    s
}

#[cfg(test)]
mod tests {
    use super::*;

    const SAMPLE: &str = "\
kube-system  coredns-abc       1/1  Running           0             3d
shop         web-1             1/1  Running           2 (5m ago)    1h
shop         web-2             0/1  CrashLoopBackOff  7 (30s ago)   1h
batch        report-x          0/1  Completed         0             2h
shop         db-0              1/2  Running           0             1d
not a pod line
";

    #[test]
    fn parses_a_line_with_restart_age() {
        let p = parse_line("shop web-1 1/1 Running 2 (5m ago) 1h").unwrap();
        assert_eq!(p.namespace, "shop");
        assert_eq!((p.ready, p.total, p.restarts), (1, 1, 2));
    }

    #[test]
    fn rejects_malformed_lines() {
        assert_eq!(parse_line("not a pod line"), None);
        assert_eq!(parse_line("ns name x/1 Running 0 1h"), None);
    }

    #[test]
    fn counts_by_status_and_namespace() {
        let s = summarise(SAMPLE);
        assert_eq!(s.by_status["Running"], 3);
        assert_eq!(s.by_status["CrashLoopBackOff"], 1);
        assert_eq!(s.by_namespace["shop"], 3);
        assert_eq!(s.skipped_lines, 1);
    }

    #[test]
    fn completed_jobs_are_not_counted_as_not_ready() {
        let s = summarise(SAMPLE);
        assert_eq!(s.not_ready, vec!["shop/db-0", "shop/web-2"]);
    }

    #[test]
    fn empty_input_is_empty_summary() {
        assert_eq!(summarise(""), Summary::default());
    }
}
