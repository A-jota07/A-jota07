#!/usr/bin/env python3
"""Gera SVGs de estatísticas do GitHub (@A-jota07) via API GraphQL."""

from __future__ import annotations

import html
import json
import os
import subprocess
import urllib.request
from pathlib import Path

USERNAME = os.environ.get("GITHUB_USERNAME", "A-jota07")
ROOT_DIR = Path(__file__).resolve().parent.parent
ASSETS_DIR = ROOT_DIR / "assets"

GRAPHQL_QUERY = """
query($login: String!) {
  user(login: $login) {
    followers { totalCount }
    repositories(first: 100, ownerAffiliations: OWNER, isFork: false, privacy: PUBLIC) {
      totalCount
      nodes {
        name
        stargazerCount
        forkCount
        languages(first: 10, orderBy: {field: SIZE, direction: DESC}) {
          edges {
            size
            node { name color }
          }
        }
      }
    }
    contributionsCollection {
      totalCommitContributions
      totalPullRequestContributions
      totalIssueContributions
      contributionCalendar {
        totalContributions
      }
    }
  }
}
"""


def get_token() -> str:
    token = os.environ.get("GITHUB_TOKEN", "").strip()
    if token:
        return token
    result = subprocess.run(
        ["gh", "auth", "token"],
        check=True,
        capture_output=True,
        text=True,
    )
    token = result.stdout.strip()
    if not token:
        raise RuntimeError("Não foi possível obter o token do GitHub.")
    return token


def fetch_github_stats(token: str) -> dict:
    payload = json.dumps(
        {"query": GRAPHQL_QUERY, "variables": {"login": USERNAME}}
    ).encode("utf-8")
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=payload,
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
            "User-Agent": f"{USERNAME}-stats-generator",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        data = json.loads(resp.read().decode("utf-8"))

    if "errors" in data:
        raise RuntimeError(f"Erro GraphQL: {data['errors']}")

    user = data.get("data", {}).get("user")
    if not user:
        raise RuntimeError("Usuário não encontrado na resposta GraphQL.")
    return user


def build_stats_svg(user: dict) -> str:
    repos_data = user["repositories"]
    repos_nodes = repos_data["nodes"]
    contribs = user["contributionsCollection"]

    total_contribs = contribs["contributionCalendar"]["totalContributions"]
    public_commits = contribs["totalCommitContributions"]
    public_repos = repos_data["totalCount"]
    total_stars = sum(repo["stargazerCount"] for repo in repos_nodes)
    total_prs = contribs["totalPullRequestContributions"]
    followers = user["followers"]["totalCount"]

    rows = [
        ("Contribuições (12m)", str(total_contribs), "#ec4899"),
        ("Commits públicos", str(public_commits), "#a855f7"),
        ("Repositórios públicos", str(public_repos), "#ec4899"),
        ("Estrelas recebidas", str(total_stars), "#a855f7"),
        ("Pull Requests", str(total_prs), "#ec4899"),
        ("Seguidores", str(followers), "#a855f7"),
    ]

    row_elements = []
    start_y = 66
    step_y = 20
    for idx, (label, value, dot_color) in enumerate(rows):
        y = start_y + idx * step_y
        row_elements.append(
            f'  <circle cx="24" cy="{y - 4}" r="3" fill="{dot_color}" />\n'
            f'  <text x="36" y="{y}" font-family="ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace" '
            f'font-size="11.5" fill="#d4d4d8">{html.escape(label)}:</text>\n'
            f'  <text x="278" y="{y}" text-anchor="end" font-family="ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace" '
            f'font-size="11.5" font-weight="700" fill="#f8fafc">{html.escape(value)}</text>'
        )

    rows_block = "\n".join(row_elements)
    safe_user = html.escape(USERNAME)

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 495 195" width="495" height="195" role="img" aria-label="GitHub Stats de {safe_user}">
  <defs>
    <linearGradient id="bgStats" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#09090b" />
      <stop offset="100%" stop-color="#0d0b14" />
    </linearGradient>
    <linearGradient id="ringGrad" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#a855f7" />
      <stop offset="100%" stop-color="#ec4899" />
    </linearGradient>
  </defs>

  <rect x="1.5" y="1.5" width="492" height="192" rx="12" fill="url(#bgStats)" stroke="#a855f7" stroke-opacity="0.55" stroke-width="1.5" />
  <path d="M 1.5 13.5 Q 1.5 1.5 13.5 1.5 L 481.5 1.5 Q 493.5 1.5 493.5 13.5 L 493.5 34 L 1.5 34 Z" fill="#140f24" />
  <line x1="1.5" y1="34" x2="493.5" y2="34" stroke="#a855f7" stroke-opacity="0.35" stroke-width="1" />

  <circle cx="18" cy="18" r="4" fill="#ec4899" />
  <circle cx="32" cy="18" r="4" fill="#a855f7" />
  <circle cx="46" cy="18" r="4" fill="#3f3f46" />
  <text x="62" y="22" font-family="ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace" font-size="11.5" font-weight="700" fill="#ec4899">
    gh stats // <tspan fill="#e4e4e7">@{safe_user}</tspan>
  </text>

{rows_block}

  <!-- Indicador circular de contribuições -->
  <circle cx="394" cy="112" r="46" fill="#140f24" fill-opacity="0.55" stroke="#27272a" stroke-width="7" />
  <circle cx="394" cy="112" r="46" fill="none" stroke="url(#ringGrad)" stroke-width="7" stroke-linecap="round" stroke-dasharray="232 289" transform="rotate(-90 394 112)" />
  <text x="394" y="114" text-anchor="middle" font-family="ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace" font-size="22" font-weight="800" fill="#f8fafc">
    {html.escape(str(total_contribs))}
  </text>
  <text x="394" y="131" text-anchor="middle" font-family="ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace" font-size="9.5" font-weight="700" letter-spacing="1.2" fill="#ec4899">
    CONTRIBS
  </text>
</svg>
"""


def build_top_langs_svg(user: dict) -> str:
    lang_totals: dict[str, dict[str, int | str]] = {}

    for repo in user["repositories"]["nodes"]:
        for edge in repo["languages"]["edges"]:
            name = edge["node"]["name"]
            color = edge["node"]["color"] or "#a855f7"
            size = int(edge["size"])
            if name not in lang_totals:
                lang_totals[name] = {"size": 0, "color": color}
            lang_totals[name]["size"] = int(lang_totals[name]["size"]) + size

    sorted_langs = sorted(
        lang_totals.items(),
        key=lambda item: int(item[1]["size"]),
        reverse=True,
    )[:6]

    total_bytes = sum(int(item[1]["size"]) for item in sorted_langs) or 1

    bar_x = 22.0
    bar_y = 58.0
    bar_w = 451.0
    bar_h = 10.0

    bar_segments = []
    cur_x = bar_x
    for idx, (name, info) in enumerate(sorted_langs):
        pct = int(info["size"]) / total_bytes
        seg_w = bar_w * pct if idx < len(sorted_langs) - 1 else (bar_x + bar_w - cur_x)
        seg_w = max(seg_w, 0.0)
        color = html.escape(str(info["color"]))
        bar_segments.append(
            f'  <rect x="{cur_x:.2f}" y="{bar_y:.1f}" width="{seg_w:.2f}" height="{bar_h:.1f}" fill="{color}" />'
        )
        cur_x += seg_w

    legend_elements = []
    col_x = [24, 258]
    row_y = [98, 128, 158]
    for idx, (name, info) in enumerate(sorted_langs):
        col = idx % 2
        row = idx // 2
        x = col_x[col]
        y = row_y[row]
        pct = (int(info["size"]) / total_bytes) * 100.0
        color = html.escape(str(info["color"]))
        safe_name = html.escape(name)
        legend_elements.append(
            f'  <circle cx="{x + 4}" cy="{y - 4}" r="4.5" fill="{color}" />\n'
            f'  <text x="{x + 16}" y="{y}" font-family="ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace" '
            f'font-size="11.5" font-weight="600" fill="#e4e4e7">{safe_name}</text>\n'
            f'  <text x="{x + 210}" y="{y}" text-anchor="end" font-family="ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace" '
            f'font-size="11.5" fill="#d8b4fe">{pct:.1f}%</text>'
        )

    safe_user = html.escape(USERNAME)
    segments_block = "\n".join(bar_segments)
    legend_block = "\n".join(legend_elements)

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 495 195" width="495" height="195" role="img" aria-label="Linguagens mais usadas por {safe_user}">
  <defs>
    <linearGradient id="bgLangs" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#09090b" />
      <stop offset="100%" stop-color="#0d0b14" />
    </linearGradient>
    <clipPath id="barClip">
      <rect x="22" y="58" width="451" height="10" rx="5" />
    </clipPath>
  </defs>

  <rect x="1.5" y="1.5" width="492" height="192" rx="12" fill="url(#bgLangs)" stroke="#a855f7" stroke-opacity="0.55" stroke-width="1.5" />
  <path d="M 1.5 13.5 Q 1.5 1.5 13.5 1.5 L 481.5 1.5 Q 493.5 1.5 493.5 13.5 L 493.5 34 L 1.5 34 Z" fill="#140f24" />
  <line x1="1.5" y1="34" x2="493.5" y2="34" stroke="#a855f7" stroke-opacity="0.35" stroke-width="1" />

  <circle cx="18" cy="18" r="4" fill="#ec4899" />
  <circle cx="32" cy="18" r="4" fill="#a855f7" />
  <circle cx="46" cy="18" r="4" fill="#3f3f46" />
  <text x="62" y="22" font-family="ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace" font-size="11.5" font-weight="700" fill="#ec4899">
    top-langs // <tspan fill="#e4e4e7">@{safe_user}</tspan>
  </text>

  <rect x="22" y="58" width="451" height="10" rx="5" fill="#18181b" />
  <g clip-path="url(#barClip)">
{segments_block}
  </g>

{legend_block}
</svg>
"""


def main() -> None:
    token = get_token()
    user = fetch_github_stats(token)

    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    (ASSETS_DIR / "github-stats.svg").write_text(build_stats_svg(user), encoding="utf-8")
    (ASSETS_DIR / "top-langs.svg").write_text(build_top_langs_svg(user), encoding="utf-8")
    print("Generated assets/github-stats.svg and assets/top-langs.svg")


if __name__ == "__main__":
    main()
