import asyncio
import argparse
from typing import List
from collectors.parivesh import PariveshCollector
from collectors.mstc import MstcCollector
from collectors.news import NewsCollector
from collectors.companies import CompanyCollector
from processor import DataProcessor
from storage import JsonStorage
from models import MiningOpportunity

async def main():
    parser = argparse.ArgumentParser(description="Mining Opportunity Discovery Engine")
    parser.add_argument("--news-key", help="NewsAPI Key")
    parser.add_argument("--dry-run", action="store_true", help="Don't save to JSON storage")
    args = parser.parse_args()

    print("🚀 Starting Mining Opportunity Discovery Engine...")

    # Initialize components
    collectors = [
        PariveshCollector(),
        MstcCollector(),
        NewsCollector(api_key=args.news_key),
        CompanyCollector()
    ]
    processor = DataProcessor()
    storage = JsonStorage()

    all_opportunities: List[MiningOpportunity] = []

    # Run collectors concurrently
    tasks = [collector.collect() for collector in collectors]
    results = await asyncio.gather(*tasks)

    for res in results:
        all_opportunities.extend(res)

    print(f"🔍 Collected {len(all_opportunities)} raw opportunities.")

    # Process and filter
    refined_opportunities = processor.process(all_opportunities)
    print(f"✨ Found {len(refined_opportunities)} unique mining-related opportunities.")

    if args.dry_run:
        print("\n--- Dry Run Output ---")
        for opp in refined_opportunities:
            print(f"[{opp.date}] {opp.company_name}: {opp.project_name} ({opp.source})")
    else:
        storage.save_opportunities(refined_opportunities)
        print("✅ Discovery process complete.")

if __name__ == "__main__":
    asyncio.run(main())
