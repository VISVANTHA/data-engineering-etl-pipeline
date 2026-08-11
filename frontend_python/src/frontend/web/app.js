(function () {
  const cfg = window.ETL_CONFIG || {};
  const API = cfg.backendUrl || "http://127.0.0.1:8765";

  const $ = (id) => document.getElementById(id);

  async function api(path, options) {
    const res = await fetch(API + path, Object.assign({
      headers: { "Accept": "application/json", "Content-Type": "application/json" }
    }, options || {}));
    return res.json();
  }

  function badge(status) {
    const s = String(status || "IDLE").toUpperCase();
    let cls = "idle";
    if (["COMPLETED", "PASS", "HEALTHY", "OK", "CONNECTED", "AVAILABLE"].indexOf(s) >= 0) cls = "ok";
    else if (["FAILED", "FAIL", "ERROR", "UNAVAILABLE"].indexOf(s) >= 0) cls = "fail";
    else if (["WARNING", "WARN", "DEGRADED", "PAUSED"].indexOf(s) >= 0) cls = "warn";
    else if (["RUNNING", "RETRYING", "QUEUED"].indexOf(s) >= 0) cls = "run";
    return '<span class="badge ' + cls + '">' + s + '</span>';
  }

  function table(el, headers, rows, onClick) {
    let html = "<thead><tr>" + headers.map(h => "<th>" + h + "</th>").join("") + "</tr></thead><tbody>";
    rows.forEach((row, idx) => {
      html += "<tr data-idx='" + idx + "'>" + row.map(c => "<td>" + c + "</td>").join("") + "</tr>";
    });
    html += "</tbody>";
    el.innerHTML = html;
    if (onClick) {
      Array.from(el.querySelectorAll("tbody tr")).forEach((tr) => {
        tr.addEventListener("click", () => onClick(Number(tr.getAttribute("data-idx"))));
      });
    }
  }

  function cards(el, items) {
    el.innerHTML = items.map(it =>
      '<div class="card"><span>' + it.label + '</span><strong>' + it.value + '</strong></div>'
    ).join("");
  }

  function renderFlow(stages) {
    const defaults = [
      "Source","Extraction","Raw Data","Transformation","Validation",
      "Data Quality","Staging","Loading","Destination"
    ];
    const byName = {};
    (stages || []).forEach(s => { byName[s.name] = s; });
    $("etl-flow").innerHTML = defaults.map(name => {
      const s = byName[name] || { status: "IDLE", duration: 0, records: 0, errors: [] };
      return '<div class="stage">' +
        badge(s.status) +
        '<div class="name">' + name + '</div>' +
        '<div class="meta">Duration: ' + (s.duration || 0) + 's<br/>Records: ' + (s.records || 0) +
        '<br/>Errors: ' + ((s.errors && s.errors.length) || 0) + '</div></div>';
    }).join("");
  }

  let cache = {};

  async function refresh() {
    const root = await api("/");
    const health = await api("/health");
    const pipelines = await api("/pipelines");
    const jobs = await api("/jobs");
    const sources = await api("/sources");
    const extractions = await api("/extractions");
    const transformations = await api("/transformations");
    const quality = await api("/data-quality");
    const loads = await api("/loads");
    const monitoring = await api("/monitoring");
    const metrics = await api("/metrics");

    cache = { root, health, pipelines, jobs, sources, extractions, transformations, quality, loads, monitoring, metrics };

    $("app-status").textContent = root.status || "unknown";
    $("backend-status").textContent = (health.status === "healthy") ? "Connected" : "Degraded";
    $("branch").textContent = root.branch || cfg.branch || "unknown";
    $("fe-version").textContent = cfg.frontendPython || root.frontend_python || "unknown";
    $("be-version").textContent = root.backend_python || "unknown";

    const plist = pipelines.pipelines || [];
    const running = plist.filter(p => p.status === "RUNNING").length;
    const completed = plist.filter(p => p.status === "COMPLETED").length;
    const failed = plist.filter(p => p.status === "FAILED").length;
    $("pipeline-status").textContent = running ? "RUNNING" : (failed ? "FAILED" : (completed ? "COMPLETED" : "IDLE"));

    const jlist = jobs.jobs || [];
    const m = metrics.metrics || monitoring.monitoring || {};
    cards($("overview-cards"), [
      { label: "Total Pipelines", value: plist.length },
      { label: "Running Pipelines", value: running },
      { label: "Completed Pipelines", value: completed },
      { label: "Failed Pipelines", value: failed },
      { label: "Queued Jobs", value: jlist.filter(j => j.status === "QUEUED").length },
      { label: "Successful Jobs", value: jlist.filter(j => j.status === "COMPLETED").length },
      { label: "Failed Jobs", value: jlist.filter(j => j.status === "FAILED").length },
      { label: "Records Processed", value: m.records_processed || 0 },
      { label: "Records Loaded", value: m.records_loaded || 0 },
      { label: "Data Quality Score", value: m.data_quality_score || 0 }
    ]);

    const latestStages = (plist.find(p => p.stages && p.stages.length) || {}).stages || [];
    renderFlow(latestStages);

    table($("pipelines-table"),
      ["Name","ID","Type","Status","Schedule","Last Run","Next Run","Duration","Processed","Loaded"],
      plist.map(p => [
        p.name, p.pipeline_id, p.type, badge(p.status), p.schedule || "",
        p.last_run ? new Date(p.last_run * 1000).toLocaleString() : "-",
        p.next_run ? new Date(p.next_run * 1000).toLocaleString() : "-",
        p.duration || "-", p.records_processed || 0, p.records_loaded || 0
      ]),
      (idx) => {
        const p = plist[idx];
        $("pipeline-detail").innerHTML = "<h3>" + p.name + "</h3>" +
          "<p>Status: " + badge(p.status) + "</p>" +
          "<pre>" + JSON.stringify(p.stages || [], null, 2) + "</pre>";
        renderFlow(p.stages || []);
      }
    );

    table($("jobs-table"),
      ["Job ID","Pipeline","Status","Started","Completed","Duration","Records","Worker","Error"],
      jlist.map(j => [
        j.job_id, j.pipeline, badge(j.status),
        j.started ? new Date(j.started * 1000).toLocaleString() : "-",
        j.completed ? new Date(j.completed * 1000).toLocaleString() : "-",
        j.duration || "-", j.records || 0, j.worker || "-", j.error || ""
      ])
    );

    table($("sources-table"),
      ["Source Name","Type","Connection","Last Extraction","Records","Status"],
      (sources.sources || []).map(s => [
        s.source_name, s.source_type, s.connection_status,
        s.last_extraction ? new Date(s.last_extraction * 1000).toLocaleString() : "-",
        s.records_extracted || 0, badge(s.status)
      ])
    );

    table($("extractions-table"),
      ["Extraction Job","Source","Started","Completed","Records","Status","Errors"],
      (extractions.extractions || []).map(e => [
        e.extraction_job, e.source,
        e.started ? new Date(e.started * 1000).toLocaleString() : "-",
        e.completed ? new Date(e.completed * 1000).toLocaleString() : "-",
        e.records_extracted || 0, badge(e.status), (e.errors || []).join("; ")
      ])
    );

    table($("transformations-table"),
      ["Transformation","Input","Output","Filtered","Enriched","Duration","Status"],
      (transformations.transformations || []).map(t => [
        t.transformation, t.input_records, t.output_records, t.filtered_records,
        t.enriched_records, t.duration, badge(t.status)
      ])
    );

    const qlist = quality.data_quality || [];
    const latestQ = qlist[0];
    if (latestQ) {
      cards($("quality-summary"), [
        { label: "Overall Quality Score", value: latestQ.overall_quality_score },
        { label: "Schema Validation", value: latestQ.schema_validation },
        { label: "Null Check", value: latestQ.null_check },
        { label: "Duplicate Check", value: latestQ.duplicate_check },
        { label: "Range Check", value: latestQ.range_check },
        { label: "Freshness Check", value: latestQ.freshness_check },
        { label: "Passed", value: latestQ.passed },
        { label: "Failed", value: latestQ.failed },
        { label: "Warnings", value: latestQ.warnings },
        { label: "Total Records", value: latestQ.total_records },
        { label: "Invalid Records", value: latestQ.invalid_records }
      ]);
    }

    table($("quality-table"),
      ["Entity","Score","Schema","Null","Duplicate","Range","Freshness"],
      qlist.map(q => [
        q.entity, q.overall_quality_score, badge(q.schema_validation), badge(q.null_check),
        badge(q.duplicate_check), badge(q.range_check), badge(q.freshness_check)
      ]),
      (idx) => {
        const q = qlist[idx];
        $("quality-detail").innerHTML = "<pre>" + JSON.stringify(q.checks || q, null, 2) + "</pre>";
      }
    );

    table($("loads-table"),
      ["Destination","Type","Records Loaded","Started","Completed","Status","Errors"],
      (loads.loads || []).map(l => [
        l.destination, l.destination_type, l.records_loaded,
        l.started ? new Date(l.started * 1000).toLocaleString() : "-",
        l.completed ? new Date(l.completed * 1000).toLocaleString() : "-",
        badge(l.status), (l.errors || []).join("; ")
      ])
    );

    cards($("monitoring-cards"), [
      { label: "Pipeline Throughput", value: m.pipeline_throughput || 0 },
      { label: "Records Processed", value: m.records_processed || 0 },
      { label: "Records Loaded", value: m.records_loaded || 0 },
      { label: "Execution Duration", value: m.execution_duration || 0 },
      { label: "Failure Count", value: m.failure_count || 0 },
      { label: "Retry Count", value: m.retry_count || 0 },
      { label: "Data Quality Score", value: m.data_quality_score || 0 }
    ]);

    const vals = [
      m.pipeline_throughput || 0,
      m.records_processed || 0,
      m.records_loaded || 0,
      m.execution_duration || 0,
      m.failure_count || 0,
      m.retry_count || 0,
      m.data_quality_score || 0,
      jlist.length
    ];
    const max = Math.max.apply(null, vals.concat([1]));
    const labels = ["Thru","Proc","Load","Dur","Fail","Retry","DQ","Jobs"];
    $("monitoring-chart").innerHTML = vals.map((v, i) =>
      '<div class="bar" style="height:' + Math.max(8, (v / max) * 120) + 'px"><span>' + labels[i] + '</span></div>'
    ).join("");

    table($("failures-table"),
      ["Job ID","Pipeline","Reason","Timestamp"],
      (monitoring.failures || []).map(f => [
        f.job_id, f.pipeline_id, f.reason,
        f.timestamp ? new Date(f.timestamp * 1000).toLocaleString() : "-"
      ])
    );
  }

  document.getElementById("nav").addEventListener("click", (e) => {
    const btn = e.target.closest("button");
    if (!btn) return;
    document.querySelectorAll(".nav button").forEach(b => b.classList.remove("active"));
    document.querySelectorAll(".section").forEach(s => s.classList.remove("active"));
    btn.classList.add("active");
    $(btn.getAttribute("data-section")).classList.add("active");
  });

  $("btn-seed").addEventListener("click", async () => {
    await api("/seed", { method: "POST", body: "{}" });
    await refresh();
  });
  $("btn-run-customer").addEventListener("click", async () => {
    await api("/pipelines/customer/run", { method: "POST", body: "{}" });
    await refresh();
  });
  $("btn-run-sales").addEventListener("click", async () => {
    await api("/pipelines/sales/run", { method: "POST", body: "{}" });
    await refresh();
  });
  $("btn-fail").addEventListener("click", async () => {
    await api("/pipelines/customer/run?force_fail=true", { method: "POST", body: JSON.stringify({ force_fail: true }) });
    await refresh();
  });

  refresh().catch((err) => {
    $("backend-status").textContent = "Disconnected";
    $("app-status").textContent = "degraded";
    console.error(err);
  });
  setInterval(() => { refresh().catch(() => {}); }, 8000);
})();
