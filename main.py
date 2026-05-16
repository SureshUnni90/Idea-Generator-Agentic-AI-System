"""
IdeaForge — Root entry point.
Usage:
  python main.py api          → start FastAPI server (port 8000)
  python main.py ui           → start Streamlit dashboard (port 8501)
  python main.py run          → run pipeline once via CLI (interactive)
  python main.py              → prints help
"""
import sys
import asyncio


def start_api():
    import uvicorn
    print("Starting IdeaForge API on http://localhost:8000")
    print("Swagger docs: http://localhost:8000/docs")
    uvicorn.run("api.main:app", host="0.0.0.0", port=8000, reload=True)


def start_ui():
    import subprocess
    print("Starting IdeaForge Streamlit UI on http://localhost:8501")
    subprocess.run(["streamlit", "run", "frontend/streamlit_app.py",
                    "--server.port", "8501", "--server.address", "0.0.0.0"])


async def run_cli():
    """Interactive CLI run — enter a product description and see results."""
    from src.orchestration.workflow import IdeaGeneratorWorkflow

    print("\n⚡ IdeaForge — Agentic Branding AI")
    print("=" * 50)
    desc = input("Product description: ").strip()
    if not desc:
        desc = "AI-powered adaptive learning platform for working professionals in India"

    comp = input("Competitor names (comma-separated, or press Enter to skip): ").strip()
    competitors = [c.strip() for c in comp.split(",") if c.strip()] if comp else ["Coursera", "Udemy"]

    request = {
        "product_description": desc,
        "business_category":   "EdTech / Online Learning",
        "target_audience":     "Working professionals aged 25–40",
        "brand_tone":          ["intelligent", "warm"],
        "competitor_names":    competitors,
        "desired_emotions":    ["confidence", "progress"],
        "country_region":      "India",
    }

    print("\n🚀 Running 11-agent pipeline...")
    wf     = IdeaGeneratorWorkflow()
    result = await wf.run(request)

    print(f"\n✅ Pipeline complete in {result.get('duration_s')}s")
    print(f"📋 {len(result['concepts'])} concepts generated:\n")

    for i, c in enumerate(result["concepts"], 1):
        print(f"  #{i} {c['name']} — {c.get('overall_score')}/100 — {c.get('archetype')}")
        for t in c.get("taglines", [])[:1]:
            print(f"      \"{t}\"")

    print("\nApprove a concept by entering its number (1-4):")
    choice = input("Choice: ").strip()

    try:
        idx     = int(choice) - 1
        concept = result["concepts"][idx]
        final   = await wf.submit_approval(approved_ids=[concept["id"]])
        if final.get("status") == "complete":
            pkg = final["package"]
            print(f"\n🎉 Brand Package: {pkg['brand_name']}")
            print(f"   Tagline: \"{pkg['tagline']}\"")
            print(f"   Hashtag: {pkg.get('hashtag','')}")
            print(f"   Score:   {pkg.get('overall_score')}/100")
            if pkg.get("pdf_path"):
                print(f"   PDF:     {pkg['pdf_path']}")
    except (ValueError, IndexError):
        print("Invalid choice — exiting.")


def print_help():
    print(__doc__)


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "help"
    if cmd == "api":
        start_api()
    elif cmd == "ui":
        start_ui()
    elif cmd == "run":
        asyncio.run(run_cli())
    else:
        print_help()
