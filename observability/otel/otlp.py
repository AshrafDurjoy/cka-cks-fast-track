"""Tiny OTLP/HTTP JSON span exporter, stdlib only, so the course needs no OpenTelemetry SDK install.
Status: unit tested (payload shape); sending is not run here. Field names follow the OTLP JSON
encoding from memory (hex ids, nanosecond strings, kind 3 = client, status 1 ok / 2 error): not checked.

  from otlp import BatchExporter
  exp = BatchExporter("http://127.0.0.1:4318/v1/traces", service="llm-gateway")
  Gateway(..., tracer=exp.add)     # call exp.flush() on a timer
"""

import json
import urllib.request


def attr(key, value):
    if isinstance(value, bool):
        v = {"boolValue": value}
    elif isinstance(value, int):
        v = {"intValue": str(value)}
    else:
        v = {"stringValue": "" if value is None else str(value)}
    return {"key": key, "value": v}


def payload(spans, service):
    return json.dumps({"resourceSpans": [{
        "resource": {"attributes": [attr("service.name", service)]},
        "scopeSpans": [{"scope": {"name": "cka-cks-fast-track"}, "spans": [{
            "traceId": s["trace_id"], "spanId": s["span_id"], "name": s["name"], "kind": 3,
            "startTimeUnixNano": str(s["start_ns"]), "endTimeUnixNano": str(s["end_ns"]),
            "attributes": [attr(k, v) for k, v in s["attributes"].items()],
            "status": {"code": 2 if s["error"] else 1},
        } for s in spans]}],
    }]})


class BatchExporter:
    def __init__(self, url, service, max_batch=512):
        self.url, self.service, self.max_batch = url, service, max_batch
        self.buf = []

    def add(self, span):
        self.buf.append(span)
        if len(self.buf) >= self.max_batch:
            self.flush()

    def flush(self):
        if not self.buf:
            return
        batch, self.buf = self.buf, []
        req = urllib.request.Request(self.url, data=payload(batch, self.service).encode(),
                                     headers={"Content-Type": "application/json"}, method="POST")
        try:
            urllib.request.urlopen(req, timeout=2).close()
        except OSError:
            pass  # tracing must never break the request path; spans are dropped
