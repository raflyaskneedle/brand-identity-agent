"""
Shared web scraping tool for Pydantic AI agents
"""
import asyncio
from typing import Any
from pydantic_ai import RunContext
from firecrawl import Firecrawl
from common.config import config
from common.logging import ApplicationLogger

logger = ApplicationLogger.get_logger(__name__)

def scrape_website_tool(agent):
    """
    Factory function to create a scrape_website tool for any Pydantic AI agent
    
    Usage:
        @scrape_website_tool(agent)
        async def scrape_website(ctx: RunContext[YourContextType], website_url: str) -> str:
            # This will be automatically implemented
    """
    firecrawl = Firecrawl(api_key=config.firecrawl_api_key)
    
    @agent.tool
    async def scrape_website(ctx: RunContext[Any], website_url: str) -> str:
        """Scrape website content using Firecrawl for comprehensive analysis"""
        try:
            logger.info(f"Starting web scraping for: {website_url}")
            
            # Use Firecrawl to crawl the website with proper scrape_options
            crawl_result = await asyncio.to_thread(
                firecrawl.crawl,
                website_url,
                limit=1,
                scrape_options={
                    'formats': ['markdown'],
                    'onlyMainContent': True,
                    'maxAge': 600000,
                    "scrapeOptions": {
                        "onlyMainContent": True,
                        "maxAge": 172800000,
                        "formats": [
                            "summary",
                            "markdown"
                        ]
                    }
                }
            )

            combined_content = ""
            pages_processed = 0

            # Handle Firecrawl response objects
            for page_data in crawl_result.data:
                try:
                    # Extract markdown content
                    markdown = None
                    if hasattr(page_data, 'markdown'):
                        markdown = page_data.markdown
                    elif isinstance(page_data, dict):
                        markdown = page_data.get('markdown')

                    # Extract source URL from metadata
                    source_url = "Unknown"
                    if hasattr(page_data, 'metadata') and page_data.metadata:
                        # Handle DocumentMetadata object
                        if hasattr(page_data.metadata, 'source_url') and page_data.metadata.source_url:
                            source_url = page_data.metadata.source_url
                        elif hasattr(page_data.metadata, 'title') and page_data.metadata.title:
                            source_url = f"Page: {page_data.metadata.title}"
                    elif isinstance(page_data, dict) and 'metadata' in page_data:
                        metadata = page_data['metadata']
                        source_url = metadata.get('sourceURL', metadata.get('source_url', 'Unknown'))

                    if markdown:
                        combined_content += f"\n\n--- {source_url} ---\n"
                        combined_content += markdown
                        pages_processed += 1

                except Exception as page_error:
                    logger.warning(f"Error processing page data: {str(page_error)}")
                    continue

            logger.info(
                f"Successfully crawled {pages_processed} pages, "
                f"{len(combined_content)} total characters from {website_url}"
            )

            return combined_content

        except Exception as e:
            logger.error(f"Failed to crawl {website_url}: {str(e)}")
            return f"Error scraping website: {str(e)}"
    
    return scrape_website
