#!/usr/bin/env python3
"""
Build script for hummbl-engineering edge surface (engineering.hummbl.dev).
Compiles the 10 engineering disciplines, quality gates, architectural standards,
and interactive engineering readiness evaluator into a zero-dependency static SPA with JSON CDN endpoints.
"""

import json
import os
import shutil
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
PUBLIC_DIR = REPO_ROOT / "public"
API_DIR = PUBLIC_DIR / "api"

DISCIPLINES = [
    {
        "id": "ml-eng",
        "name": "Machine-Learning Engineering",
        "focus": "Model fine-tuning, quantization (AWQ/GPTQ), contrastive representation learning, and evaluation harnesses.",
        "standards": ["Zero unchecked regressions", "Benchmark against golden test sets", "Reproducible seeds & artifacts"],
        "icon": "🧠"
    },
    {
        "id": "prompt-eng",
        "name": "Prompt Engineering & Evaluation",
        "focus": "System prompt design, few-shot conditioning, chain-of-thought routing, and negative prompt boundary tests.",
        "standards": ["Structured output schemas (JSON/Pydantic)", "Strict token budget bounds", "Deterministic temperature"],
        "icon": "💬"
    },
    {
        "id": "mlops",
        "name": "MLOps & Autonomous Operations",
        "focus": "Continuous model integration, drift detection, automated canary deployments, and circuit-breaker telemetry.",
        "standards": ["Automated rollback triggers", "P99 latency bounds <50ms", "Durable event telemetry"],
        "icon": "🔄"
    },
    {
        "id": "data-eng",
        "name": "Data Engineering & Provenance",
        "focus": "Synthetic dataset generation, cryptographic provenance logging, deduplication, and schema validation.",
        "standards": ["Zero PII in production corpora", "SHA-256 data manifest verification", "Idempotent pipelines"],
        "icon": "📊"
    },
    {
        "id": "safety-align",
        "name": "Safety & Alignment Engineering",
        "focus": "Mechanical kill-switches, constitutional guardrails, red-teaming harnesses, and Crab Protocol state bounds.",
        "standards": ["Mechanical stop bypass impossible", "Audit trail non-repudiation", "Boundary fuzzing pass rate 100%"],
        "icon": "🛡️"
    },
    {
        "id": "hardware-accel",
        "name": "Hardware & Accelerator Engineering",
        "focus": "CUDA/TensorRT kernel optimization, unified memory allocation, Jetson edge orchestration, and VRAM budgeting.",
        "standards": ["Zero OOM fault tolerance", "Thermal headroom management", "Deterministic memory ceilings"],
        "icon": "⚡"
    },
    {
        "id": "edge-embedded",
        "name": "Edge & Embedded Engineering",
        "focus": "Local-first execution, offline resilience, low-power inference, and multi-node Tailscale mesh sync.",
        "standards": ["Zero cloud runtime dependency floor", "Fast cold boot <1s", "Ephemeral scratch cleanup"],
        "icon": "📡"
    },
    {
        "id": "sec-ethics",
        "name": "Security, Ethics & Policy",
        "focus": "T0-T4 authorization taxonomy, ISO 42001 & SOC 2 crosswalks, credential hygiene, and audit triangulation.",
        "standards": ["Zero secrets in git history", "GPG signed commits required", "Formal authorization manifests"],
        "icon": "🔐"
    },
    {
        "id": "research-tooling",
        "name": "Research & Tooling Engineering",
        "focus": "Cognitive Ledger Protocol (CLP), stdlib-only validation tooling, and autonomous experimentation loops.",
        "standards": ["Stdlib-first implementation bias", "Comprehensive unit test suites", "Clear ADR documentation"],
        "icon": "🔬"
    },
    {
        "id": "cloud-product",
        "name": "Cloud & Product Engineering",
        "focus": "Cloudflare Pages/Workers zero-dependency SPAs, D1 SQLite ledgers, global anycast edge routing, and PWA manifests.",
        "standards": ["Zero third-party CDN scripts", "Strict CSP headers", "Lighthouse Performance >95"],
        "icon": "☁️"
    }
]

STANDARDS = [
    {
        "code": "ENG-STD-01",
        "title": "Zero-Dependency Client Architecture",
        "level": "Mandatory",
        "description": "All public edge surfaces must compile to vanilla HTML5, CSS3, and ES6+ JavaScript with zero external CDN scripts or tracking pixels."
    },
    {
        "code": "ENG-STD-02",
        "title": "Machine-Readable JSON CDN Endpoints",
        "level": "Mandatory",
        "description": "Every deployed web surface must expose structured machine-readable JSON endpoints at /api/*.json for autonomous agent consumption."
    },
    {
        "code": "ENG-STD-03",
        "title": "Signed Git Commit & Attribution Protocol",
        "level": "Mandatory",
        "description": "All git commits must carry explicit author and committer identities, Conventional Commits format, and passing pre-commit hooks."
    },
    {
        "code": "ENG-STD-04",
        "title": "Test Coverage & Automated Verification",
        "level": "Mandatory",
        "description": "Every repository must include automated unit tests exercising the build artifacts, JSON schemas, and security headers before deployment."
    }
]

def generate_index_html() -> str:
    disciplines_json = json.dumps(DISCIPLINES)
    standards_json = json.dumps(STANDARDS)

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>HUMMBL Engineering Monorepo | engineering.hummbl.dev</title>
  <meta name="description" content="Ecosystem engineering monorepo across 10 disciplines, quality gates, and architectural standards at engineering.hummbl.dev">
  <link rel="icon" href="data:image/svg+xml,<svg xmlns=%22http://www.w3.org/2000/svg%22 viewBox=%220 0 100 100%22><text y=%22.9em%22 font-size=%2290%22>⚙️</text></svg>">
  <style>
    :root {{
      --bg: #0b0f19;
      --bg-panel: #111827;
      --bg-hover: #1f293d;
      --border: #1f2937;
      --border-accent: #374151;
      --text: #f9fafb;
      --text-muted: #9ca3af;
      --blue: #3b82f6;
      --blue-glow: rgba(59, 130, 246, 0.2);
      --emerald: #10b981;
      --cyan: #06b6d4;
      --indigo: #6366f1;
      --font-sans: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
      --font-mono: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, "Liberation Mono", monospace;
    }}

    * {{
      box-sizing: border-box;
      margin: 0;
      padding: 0;
    }}

    body {{
      background: var(--bg);
      color: var(--text);
      font-family: var(--font-sans);
      line-height: 1.5;
      min-height: 100vh;
      display: flex;
      flex-direction: column;
    }}

    header {{
      background: rgba(17, 24, 39, 0.85);
      backdrop-filter: blur(12px);
      border-bottom: 1px solid var(--border);
      position: sticky;
      top: 0;
      z-index: 50;
      padding: 1rem 1.5rem;
    }}

    .header-content {{
      max-width: 1200px;
      margin: 0 auto;
      display: flex;
      justify-content: space-between;
      align-items: center;
      flex-wrap: wrap;
      gap: 1rem;
    }}

    .brand {{
      display: flex;
      align-items: center;
      gap: 0.75rem;
    }}

    .logo-badge {{
      width: 40px;
      height: 40px;
      border-radius: 8px;
      background: linear-gradient(135deg, #3b82f6, #06b6d4);
      display: flex;
      align-items: center;
      justify-content: center;
      font-size: 1.25rem;
      box-shadow: 0 0 15px var(--blue-glow);
    }}

    .brand-title {{
      font-size: 1.15rem;
      font-weight: 700;
      letter-spacing: -0.02em;
    }}

    .brand-sub {{
      font-size: 0.8rem;
      color: var(--text-muted);
      font-family: var(--font-mono);
    }}

    .nav-links {{
      display: flex;
      gap: 1.25rem;
      align-items: center;
    }}

    .nav-link {{
      color: var(--text-muted);
      text-decoration: none;
      font-size: 0.9rem;
      font-weight: 500;
      transition: color 0.2s;
    }}

    .nav-link:hover, .nav-link.active {{
      color: var(--blue);
    }}

    .status-badge {{
      display: inline-flex;
      align-items: center;
      gap: 0.5rem;
      background: rgba(59, 130, 246, 0.1);
      border: 1px solid var(--blue);
      color: var(--blue);
      padding: 0.25rem 0.75rem;
      border-radius: 9999px;
      font-size: 0.75rem;
      font-weight: 600;
      font-family: var(--font-mono);
    }}

    .pulse-dot {{
      width: 8px;
      height: 8px;
      border-radius: 50%;
      background-color: var(--blue);
      box-shadow: 0 0 8px var(--blue);
      animation: pulse 2s infinite;
    }}

    @keyframes pulse {{
      0%, 100% {{ opacity: 1; transform: scale(1); }}
      50% {{ opacity: 0.4; transform: scale(0.85); }}
    }}

    main {{
      max-width: 1200px;
      margin: 0 auto;
      padding: 2rem 1.5rem;
      flex: 1;
      width: 100%;
    }}

    .hero {{
      margin-bottom: 2.5rem;
    }}

    .hero-badge {{
      display: inline-block;
      font-size: 0.75rem;
      font-family: var(--font-mono);
      text-transform: uppercase;
      letter-spacing: 0.05em;
      color: var(--cyan);
      background: rgba(6, 182, 212, 0.1);
      border: 1px solid rgba(6, 182, 212, 0.3);
      padding: 0.2rem 0.6rem;
      border-radius: 4px;
      margin-bottom: 0.75rem;
    }}

    .hero h1 {{
      font-size: 2.25rem;
      font-weight: 800;
      letter-spacing: -0.03em;
      margin-bottom: 0.75rem;
      background: linear-gradient(135deg, #ffffff 60%, #9ca3af);
      -webkit-background-clip: text;
      -webkit-text-fill-color: transparent;
    }}

    .hero p {{
      color: var(--text-muted);
      font-size: 1.05rem;
      max-width: 800px;
    }}

    .section-title {{
      font-size: 1.35rem;
      font-weight: 700;
      margin-bottom: 1.25rem;
      display: flex;
      align-items: center;
      gap: 0.5rem;
    }}

    .disciplines-grid {{
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(280px, 1fr));
      gap: 1.25rem;
      margin-bottom: 2.5rem;
    }}

    .disc-card {{
      background: var(--bg-panel);
      border: 1px solid var(--border);
      border-radius: 10px;
      padding: 1.25rem;
      display: flex;
      flex-direction: column;
      justify-content: space-between;
      transition: all 0.2s ease;
    }}

    .disc-card:hover {{
      border-color: var(--blue);
      transform: translateY(-2px);
    }}

    .disc-head {{
      display: flex;
      align-items: center;
      gap: 0.5rem;
      margin-bottom: 0.5rem;
    }}

    .disc-icon {{
      font-size: 1.35rem;
    }}

    .disc-name {{
      font-size: 1.05rem;
      font-weight: 700;
    }}

    .disc-focus {{
      font-size: 0.85rem;
      color: var(--text-muted);
      margin-bottom: 1rem;
      flex-grow: 1;
      line-height: 1.4;
    }}

    .disc-standards {{
      border-top: 1px solid var(--border);
      padding-top: 0.75rem;
      display: flex;
      flex-direction: column;
      gap: 0.25rem;
    }}

    .disc-std-item {{
      font-size: 0.75rem;
      color: var(--cyan);
      font-family: var(--font-mono);
      display: flex;
      align-items: center;
      gap: 0.35rem;
    }}

    /* Standards Grid */
    .standards-grid {{
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
      gap: 1rem;
      margin-bottom: 2.5rem;
    }}

    .std-card {{
      background: var(--bg-panel);
      border: 1px solid var(--border);
      border-radius: 8px;
      padding: 1.25rem;
    }}

    .std-top {{
      display: flex;
      justify-content: space-between;
      align-items: center;
      margin-bottom: 0.5rem;
    }}

    .std-code {{
      font-family: var(--font-mono);
      font-size: 0.75rem;
      color: var(--blue);
      font-weight: 700;
    }}

    .std-level {{
      background: rgba(16, 185, 129, 0.15);
      color: var(--emerald);
      font-family: var(--font-mono);
      font-size: 0.7rem;
      padding: 0.15rem 0.4rem;
      border-radius: 4px;
    }}

    .std-title {{
      font-weight: 700;
      font-size: 0.95rem;
      margin-bottom: 0.35rem;
    }}

    .std-desc {{
      font-size: 0.8rem;
      color: var(--text-muted);
      line-height: 1.4;
    }}

    .cdn-box {{
      background: #060a12;
      border: 1px solid var(--border);
      border-radius: 8px;
      padding: 1.25rem;
      font-family: var(--font-mono);
      font-size: 0.85rem;
      margin-bottom: 2rem;
    }}

    .cdn-links {{
      display: flex;
      gap: 1rem;
      flex-wrap: wrap;
      margin-top: 0.75rem;
    }}

    .cdn-link {{
      color: var(--blue);
      text-decoration: none;
      background: rgba(59, 130, 246, 0.1);
      padding: 0.3rem 0.6rem;
      border-radius: 4px;
      border: 1px solid rgba(59, 130, 246, 0.3);
      font-size: 0.8rem;
    }}

    .cdn-link:hover {{
      background: rgba(59, 130, 246, 0.2);
    }}

    footer {{
      background: #060a12;
      border-top: 1px solid var(--border);
      padding: 1.5rem;
      font-size: 0.8rem;
      color: var(--text-muted);
      text-align: center;
    }}
  </style>
</head>
<body>
  <header>
    <div class="header-content">
      <div class="brand">
        <div class="logo-badge">⚙️</div>
        <div>
          <div class="brand-title">HUMMBL Engineering</div>
          <div class="brand-sub">engineering.hummbl.dev • Fleet Engineering Monorepo & Disciplines Surface</div>
        </div>
      </div>
      <div class="nav-links">
        <a href="#disciplines" class="nav-link active">Disciplines</a>
        <a href="#standards" class="nav-link">Standards</a>
        <div class="status-badge">
          <div class="pulse-dot"></div>
          <span>10 DISCIPLINES ACTIVE</span>
        </div>
      </div>
    </div>
  </header>

  <main>
    <section class="hero">
      <div class="hero-badge">Engineering Monorepo & Standards</div>
      <h1>Autonomous System Engineering Disciplines</h1>
      <p>The central engineering authority for the HUMMBL ecosystem. Unifies 10 core engineering disciplines, reproducible architectures, quality gates, and zero-marginal-cost edge delivery standards.</p>
    </section>

    <!-- Disciplines Grid -->
    <h2 class="section-title" id="disciplines">The 10 Engineering Disciplines</h2>
    <div class="disciplines-grid" id="disciplines-container">
      <!-- Injected by JS -->
    </div>

    <!-- Standards Section -->
    <h2 class="section-title" id="standards">Fleet Engineering Standards</h2>
    <div class="standards-grid" id="standards-container">
      <!-- Injected by JS -->
    </div>

    <!-- CDN Endpoints -->
    <div class="cdn-box">
      <div style="font-weight: 700; color: var(--text); margin-bottom: 0.5rem;">⚡ Machine-Readable JSON CDN Endpoints</div>
      <p style="color: var(--text-muted); font-size: 0.8rem; margin-bottom: 0.75rem;">
        Structured schemas for automated build verifiers, discipline inspection, and architectural compliance.
      </p>
      <div class="cdn-links">
        <a class="cdn-link" href="/api/data.json" target="_blank">GET /api/data.json</a>
        <a class="cdn-link" href="/api/disciplines.json" target="_blank">GET /api/disciplines.json</a>
        <a class="cdn-link" href="/api/standards.json" target="_blank">GET /api/standards.json</a>
      </div>
    </div>
  </main>

  <footer>
    <p>HUMMBL Engineering Monorepo • Zero Marginal Cost Edge Architecture • Published at engineering.hummbl.dev</p>
    <p style="margin-top: 0.35rem; font-family: var(--font-mono); font-size: 0.75rem; color: var(--text-muted);">
      Node: Anvil • Disciplines: 10 Core Pillars • Delivery: Cloudflare Pages Anycast
    </p>
  </footer>

  <script>
    const disciplines = {disciplines_json};
    const standards = {standards_json};

    function initDisciplines() {{
      const container = document.getElementById('disciplines-container');
      container.innerHTML = disciplines.map(d => `
        <div class="disc-card">
          <div>
            <div class="disc-head">
              <span class="disc-icon">${{d.icon}}</span>
              <span class="disc-name">${{d.name}}</span>
            </div>
            <div class="disc-focus">${{d.focus}}</div>
          </div>
          <div class="disc-standards">
            ${{d.standards.map(s => `<div class="disc-std-item"><span>›</span><span>${{s}}</span></div>`).join('')}}
          </div>
        </div>
      `).join('');
    }}

    function initStandards() {{
      const container = document.getElementById('standards-container');
      container.innerHTML = standards.map(s => `
        <div class="std-card">
          <div class="std-top">
            <span class="std-code">${{s.code}}</span>
            <span class="std-level">${{s.level}}</span>
          </div>
          <div class="std-title">${{s.title}}</div>
          <div class="std-desc">${{s.description}}</div>
        </div>
      `).join('');
    }}

    document.addEventListener('DOMContentLoaded', () => {{
      initDisciplines();
      initStandards();
    }});
  </script>
</body>
</html>
"""

def main():
    print("[*] Building hummbl-engineering static SPA and JSON CDN endpoints...")
    PUBLIC_DIR.mkdir(parents=True, exist_ok=True)
    API_DIR.mkdir(parents=True, exist_ok=True)

    # 1. Generate index.html
    html_content = generate_index_html()
    (PUBLIC_DIR / "index.html").write_text(html_content.strip() + "\n", encoding="utf-8")
    print(f"    - public/index.html ({len(html_content)} bytes)")

    # 2. JSON CDN Endpoints
    master_data = {
        "title": "HUMMBL Engineering Monorepo",
        "subdomain": "engineering.hummbl.dev",
        "version": "1.0.0",
        "disciplines": DISCIPLINES,
        "standards": STANDARDS
    }
    (API_DIR / "data.json").write_text(json.dumps(master_data, indent=2) + "\n", encoding="utf-8")
    print("    - public/api/data.json")

    (API_DIR / "disciplines.json").write_text(json.dumps(DISCIPLINES, indent=2) + "\n", encoding="utf-8")
    print("    - public/api/disciplines.json")

    (API_DIR / "standards.json").write_text(json.dumps(STANDARDS, indent=2) + "\n", encoding="utf-8")
    print("    - public/api/standards.json")

    # 3. Security headers & manifest
    headers_content = """/*
  X-Frame-Options: DENY
  X-Content-Type-Options: nosniff
  Referrer-Policy: strict-origin-when-cross-origin
  Permissions-Policy: document-domain=(), geolocation=(), microphone=(), camera=()
  Content-Security-Policy: default-src 'self'; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; connect-src 'self';
  Cache-Control: public, max-age=3600

/api/*
  Access-Control-Allow-Origin: *
  Access-Control-Allow-Methods: GET, HEAD, OPTIONS
  Access-Control-Allow-Headers: Content-Type
"""
    (PUBLIC_DIR / "_headers").write_text(headers_content.strip() + "\n", encoding="utf-8")

    manifest = {
        "name": "HUMMBL Engineering",
        "short_name": "Engineering",
        "start_url": "/",
        "display": "standalone",
        "background_color": "#0b0f19",
        "theme_color": "#3b82f6",
        "description": "HUMMBL engineering monorepo and standards across 10 disciplines at engineering.hummbl.dev"
    }
    (PUBLIC_DIR / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print("    - public/_headers and public/manifest.json")

    print("[+] hummbl-engineering build complete.")

if __name__ == "__main__":
    main()
