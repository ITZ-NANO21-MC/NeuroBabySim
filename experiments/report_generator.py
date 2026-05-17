# experiments/report_generator.py
"""
ReportGenerator: Genera reportes HTML/Markdown a partir de resultados de experimentos.
Soporta tanto reportes de experimentos individuales como comparaciones A/B.
"""

import json
import os
from datetime import datetime
from typing import Dict, List, Optional, Any


class ReportGenerator:
    """Genera reportes legibles en HTML y Markdown."""

    @staticmethod
    def from_experiment_json(json_path: str, output_format: str = "html") -> str:
        """Genera un reporte a partir de un JSON de experimento individual."""
        with open(json_path, 'r') as f:
            data = json.load(f)

        if output_format == "html":
            return ReportGenerator._generate_single_html(data, json_path)
        else:
            return ReportGenerator._generate_single_markdown(data, json_path)

    @staticmethod
    def from_ab_test_json(json_path: str, output_format: str = "html") -> str:
        """Genera un reporte a partir de un JSON de test A/B."""
        with open(json_path, 'r') as f:
            data = json.load(f)

        if output_format == "html":
            return ReportGenerator._generate_ab_html(data, json_path)
        else:
            return ReportGenerator._generate_ab_markdown(data, json_path)

    @staticmethod
    def _generate_single_html(data: Dict, source_path: str) -> str:
        """Genera reporte HTML para un experimento individual."""
        summary = data.get("summary", {})
        metrics = summary.get("metrics", {})
        total_samples = summary.get("total_samples", 0)
        ticks = data.get("ticks", [])

        # Construir filas de la tabla de métricas
        metric_rows = ""
        for key, val in metrics.items():
            if "mean" in val:
                metric_rows += f"""
                <tr>
                    <td>{key}</td>
                    <td>{val['mean']:.4f}</td>
                    <td>{val['min']:.4f}</td>
                    <td>{val['max']:.4f}</td>
                    <td><strong>{val['final']:.4f}</strong></td>
                </tr>"""
            elif "distribution" in val:
                dist_str = ", ".join(f"{k}: {v}" for k, v in val['distribution'].items())
                metric_rows += f"""
                <tr>
                    <td>{key}</td>
                    <td colspan="3">{dist_str}</td>
                    <td><strong>{val.get('most_common', 'N/A')}</strong></td>
                </tr>"""

        html = f"""<!DOCTYPE html>
<html lang="es">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>NeuroBabySim - Reporte de Experimento</title>
    <style>
        * {{ margin: 0; padding: 0; box-sizing: border-box; }}
        body {{ font-family: 'Segoe UI', Tahoma, sans-serif; background: #0f0f1a; color: #e0e0e0; padding: 40px; }}
        .container {{ max-width: 900px; margin: 0 auto; }}
        h1 {{ color: #7c4dff; font-size: 2em; margin-bottom: 8px; }}
        h2 {{ color: #448aff; margin: 30px 0 15px; border-bottom: 1px solid #333; padding-bottom: 8px; }}
        .meta {{ color: #888; font-size: 0.9em; margin-bottom: 30px; }}
        table {{ width: 100%; border-collapse: collapse; margin: 15px 0; }}
        th {{ background: #1a1a2e; color: #7c4dff; padding: 12px; text-align: left; }}
        td {{ padding: 10px 12px; border-bottom: 1px solid #222; }}
        tr:hover {{ background: #1a1a2e; }}
        .badge {{ display: inline-block; padding: 4px 12px; border-radius: 12px; font-size: 0.85em; }}
        .badge-ok {{ background: #1b5e20; color: #a5d6a7; }}
        .badge-warn {{ background: #e65100; color: #ffcc80; }}
        .footer {{ margin-top: 40px; padding-top: 20px; border-top: 1px solid #333; color: #666; font-size: 0.8em; }}
    </style>
</head>
<body>
<div class="container">
    <h1>🧠 NeuroBabySim — Reporte de Experimento</h1>
    <p class="meta">Fuente: {os.path.basename(source_path)} | Muestras: {total_samples} | Ticks: {ticks[-1] if ticks else 'N/A'}</p>

    <h2>📊 Métricas Recolectadas</h2>
    <table>
        <thead>
            <tr><th>Métrica</th><th>Media</th><th>Min</th><th>Max</th><th>Final</th></tr>
        </thead>
        <tbody>
            {metric_rows}
        </tbody>
    </table>

    <div class="footer">
        Generado por NeuroBabySim ReportGenerator — {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
    </div>
</div>
</body>
</html>"""

        output_path = source_path.replace('.json', '_report.html')
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(html)
        print(f"[ReportGenerator] Reporte HTML generado: {output_path}")
        return output_path

    @staticmethod
    def _generate_single_markdown(data: Dict, source_path: str) -> str:
        """Genera reporte Markdown para un experimento individual."""
        summary = data.get("summary", {})
        metrics = summary.get("metrics", {})
        total_samples = summary.get("total_samples", 0)

        lines = [
            f"# 🧠 NeuroBabySim — Reporte de Experimento",
            f"",
            f"**Fuente:** `{os.path.basename(source_path)}`  ",
            f"**Muestras:** {total_samples}  ",
            f"**Generado:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
            f"",
            f"## 📊 Métricas",
            f"",
            f"| Métrica | Media | Min | Max | Final |",
            f"|---|---|---|---|---|",
        ]

        for key, val in metrics.items():
            if "mean" in val:
                lines.append(f"| {key} | {val['mean']:.4f} | {val['min']:.4f} | {val['max']:.4f} | **{val['final']:.4f}** |")
            elif "distribution" in val:
                dist_str = ", ".join(f"{k}: {v}" for k, v in val['distribution'].items())
                lines.append(f"| {key} | {dist_str} | — | — | **{val.get('most_common', 'N/A')}** |")

        md = "\n".join(lines)
        output_path = source_path.replace('.json', '_report.md')
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(md)
        print(f"[ReportGenerator] Reporte Markdown generado: {output_path}")
        return output_path

    @staticmethod
    def _generate_ab_html(data: Dict, source_path: str) -> str:
        """Genera reporte HTML para un test A/B."""
        variant_a = data.get("variant_a", {}).get("name", "Variante A")
        variant_b = data.get("variant_b", {}).get("name", "Variante B")
        runs = data.get("runs", [])

        # Construir tablas de comparación por corrida
        runs_html = ""
        for i, run in enumerate(runs):
            comp = run.get("comparison", {})
            metrics = comp.get("metrics_comparison", {})

            rows = ""
            for key, val in metrics.items():
                if "a_mean" in val:
                    pct = val.get("pct_change", 0)
                    arrow = "▲" if pct > 0 else "▼" if pct < 0 else "="
                    color = "#4caf50" if pct > 0 else "#f44336" if pct < 0 else "#888"
                    winner = val.get("winner", "")
                    rows += f"""
                    <tr>
                        <td>{key}</td>
                        <td>{val['a_mean']:.4f}</td>
                        <td>{val['b_mean']:.4f}</td>
                        <td style="color: {color}; font-weight: bold;">{arrow} {pct:+.1f}%</td>
                        <td>{winner}</td>
                    </tr>"""
                elif "a_distribution" in val:
                    dist_a = ", ".join(f"{k}:{v}" for k, v in val.get('a_distribution', {}).items())
                    dist_b = ", ".join(f"{k}:{v}" for k, v in val.get('b_distribution', {}).items())
                    rows += f"""
                    <tr>
                        <td>{key}</td>
                        <td>{dist_a}</td>
                        <td>{dist_b}</td>
                        <td>—</td>
                        <td>—</td>
                    </tr>"""

            runs_html += f"""
            <h3>Corrida {i+1} (seed={comp.get('seed', '?')})</h3>
            <table>
                <thead><tr><th>Métrica</th><th>🅰️ {variant_a}</th><th>🅱️ {variant_b}</th><th>Δ%</th><th>Ganador</th></tr></thead>
                <tbody>{rows}</tbody>
            </table>"""

        html = f"""<!DOCTYPE html>
<html lang="es">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>NeuroBabySim — Test A/B</title>
    <style>
        * {{ margin: 0; padding: 0; box-sizing: border-box; }}
        body {{ font-family: 'Segoe UI', Tahoma, sans-serif; background: #0f0f1a; color: #e0e0e0; padding: 40px; }}
        .container {{ max-width: 1000px; margin: 0 auto; }}
        h1 {{ color: #7c4dff; font-size: 2em; margin-bottom: 8px; }}
        h2 {{ color: #448aff; margin: 30px 0 15px; border-bottom: 1px solid #333; padding-bottom: 8px; }}
        h3 {{ color: #80cbc4; margin: 20px 0 10px; }}
        .meta {{ color: #888; font-size: 0.9em; margin-bottom: 30px; }}
        .vs-box {{ display: flex; justify-content: center; gap: 40px; margin: 20px 0; padding: 20px; background: #1a1a2e; border-radius: 12px; }}
        .vs-card {{ text-align: center; padding: 15px 30px; border-radius: 8px; }}
        .vs-card.a {{ border: 2px solid #7c4dff; }}
        .vs-card.b {{ border: 2px solid #ff6e40; }}
        .vs-label {{ font-size: 2em; }}
        table {{ width: 100%; border-collapse: collapse; margin: 15px 0; }}
        th {{ background: #1a1a2e; color: #7c4dff; padding: 12px; text-align: left; }}
        td {{ padding: 10px 12px; border-bottom: 1px solid #222; }}
        tr:hover {{ background: #1a1a2e; }}
        .footer {{ margin-top: 40px; padding-top: 20px; border-top: 1px solid #333; color: #666; font-size: 0.8em; }}
    </style>
</head>
<body>
<div class="container">
    <h1>🧪 NeuroBabySim — Reporte Test A/B</h1>
    <p class="meta">Corridas: {len(runs)} | Seed base: {data.get('seed_base', '?')} | Generado: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>

    <div class="vs-box">
        <div class="vs-card a">
            <div class="vs-label">🅰️</div>
            <div><strong>{variant_a}</strong></div>
        </div>
        <div style="display: flex; align-items: center; font-size: 2em; color: #666;">VS</div>
        <div class="vs-card b">
            <div class="vs-label">🅱️</div>
            <div><strong>{variant_b}</strong></div>
        </div>
    </div>

    <h2>📊 Resultados por Corrida</h2>
    {runs_html}

    <div class="footer">
        Generado por NeuroBabySim ReportGenerator — {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
    </div>
</div>
</body>
</html>"""

        output_path = source_path.replace('.json', '_report.html')
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(html)
        print(f"[ReportGenerator] Reporte A/B HTML generado: {output_path}")
        return output_path

    @staticmethod
    def _generate_ab_markdown(data: Dict, source_path: str) -> str:
        """Genera reporte Markdown para un test A/B."""
        variant_a = data.get("variant_a", {}).get("name", "Variante A")
        variant_b = data.get("variant_b", {}).get("name", "Variante B")
        runs = data.get("runs", [])

        lines = [
            f"# 🧪 NeuroBabySim — Reporte Test A/B",
            f"",
            f"**🅰️ {variant_a}** vs **🅱️ {variant_b}**  ",
            f"**Corridas:** {len(runs)} | **Seed base:** {data.get('seed_base', '?')}  ",
            f"**Generado:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
            f"",
        ]

        for i, run in enumerate(runs):
            comp = run.get("comparison", {})
            metrics = comp.get("metrics_comparison", {})

            lines.append(f"## Corrida {i+1} (seed={comp.get('seed', '?')})")
            lines.append(f"")
            lines.append(f"| Métrica | 🅰️ {variant_a} | 🅱️ {variant_b} | Δ% | Ganador |")
            lines.append(f"|---|---|---|---|---|")

            for key, val in metrics.items():
                if "a_mean" in val:
                    pct = val.get("pct_change", 0)
                    arrow = "▲" if pct > 0 else "▼" if pct < 0 else "="
                    lines.append(f"| {key} | {val['a_mean']:.4f} | {val['b_mean']:.4f} | {arrow} {pct:+.1f}% | {val.get('winner', '')} |")
                elif "a_distribution" in val:
                    da = val.get('a_most_common', 'N/A')
                    db = val.get('b_most_common', 'N/A')
                    lines.append(f"| {key} | {da} | {db} | — | — |")

            lines.append(f"")

        md = "\n".join(lines)
        output_path = source_path.replace('.json', '_report.md')
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(md)
        print(f"[ReportGenerator] Reporte A/B Markdown generado: {output_path}")
        return output_path
