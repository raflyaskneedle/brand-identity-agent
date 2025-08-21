"""
Market Analyst Agent
Handles market research and company intelligence gathering from website URLs using Pydantic AI
"""
import asyncio
import time
from typing import Any, Dict

from openai import OpenAI
from common.config import config
from common.logging import ApplicationLogger
import logfire
from pydantic import BaseModel, Field
from pydantic_ai import Agent, RunContext
from pydantic_ai.models.openai import OpenAIModel, OpenAIResponsesModel, OpenAIResponsesModelSettings
from pydantic_ai.providers.openai import OpenAIProvider


from .prompts import (
    MARKET_ANALYST_SYSTEM_PROMPT,
    PROMPT_GENERATOR_SYSTEM_PROMPT,
)
from .tools import scrape_website_tool
from .utils import configure_logfire
from .utils.logfire_config import log_agent_execution, log_tool_usage

class MarketResearchData(BaseModel):
    """Market research output structure with detailed field descriptions"""
    brand_name: str = Field(description="The official brand name as detected from the website")
    category: str = Field(description="Primary product category (e.g., Beauty, Food & Beverage, Fashion, Pet Wellness)")
    sub_category: str = Field(description="Specific product subcategory (e.g., Haircare, Clean Makeup, Protein Snacks, UGC Jewelry)")
    industry_vertical: str = Field(description="Broader industry classification (e.g., Consumer Packaged Goods, Technology, Healthcare)")
    markets: list[str] = Field(description="Specific target markets detected from website analysis (e.g., ['USA', 'UK', 'Singapore'])")


class WebsiteAnalysisContext(BaseModel):
    """Context for website analysis"""
    website_url: str


class DeepResearchData(BaseModel):
    """Deep research findings from website analysis"""
    brand_name: str = Field(description="Brand name")
    website_url: str = Field(description="Website URL")
    deep_research_output: str = Field(description="Deep research output")
    category: str = Field(description="Primary product category (e.g., Beauty, Food & Beverage, Fashion, Pet Wellness)")
    sub_category: str = Field(description="Specific product subcategory (e.g., Haircare, Clean Makeup, Protein Snacks, UGC Jewelry)")
    industry_vertical: str = Field(description="Broader industry classification (e.g., Consumer Packaged Goods, Technology, Healthcare)")
    markets: list[str] = Field(description="Specific target markets detected from website analysis (e.g., ['USA', 'UK', 'Singapore'])")



class MarketAnalystAgent:
    """
    Market Analyst Agent for comprehensive market research using Pydantic AI
    Analyzes websites to extract business intelligence and market positioning
    """

    def __init__(self, model: str = "openai:gpt-4o"):
        self.model = model
        self.logger = ApplicationLogger.get_logger(__name__)

        # Configure Logfire for AI monitoring
        configure_logfire()

        # Initialize OpenAI model for all agents
        openai_model = OpenAIModel(
            model_name="gpt-4o",
            provider=OpenAIProvider(api_key=config.openai_api_key)
        )

        # Main Market Analyst Agent
        self.agent = Agent(
            model=openai_model,
            output_type=MarketResearchData,
            system_prompt=MARKET_ANALYST_SYSTEM_PROMPT,
            deps_type=WebsiteAnalysisContext,
        )

        # Research Prompt Generator Sub-Agent
        self.prompt_generator = Agent(
            model=openai_model,
            system_prompt=PROMPT_GENERATOR_SYSTEM_PROMPT,
            deps_type=WebsiteAnalysisContext,
        )

        # Direct OpenAI client for o3-mini deep research
        self.openai_client = OpenAI(
            api_key=config.openai_api_key,
            organization='org-X3sWDOgcIGH20x2WSR4tJWKc'
        )

        # Register shared web scraping tool for main agent
        scrape_website_tool(self.agent)




    async def analyze_market_from_website(self, website_url: str) -> DeepResearchData:
        """
        Analyze market positioning and business intelligence from website URL using multi-agent approach
        """
        with logfire.span("market_analyst.analyze_market", website_url=website_url) as span:
            self.logger.info(f"Starting market analysis for: {website_url}")

            try:
                context = WebsiteAnalysisContext(website_url=website_url)

                # Phase 1: Initial analysis
                with logfire.span("phase1.initial_analysis"):
                    initial_result = await self.agent.run(
                        f"Analyze {website_url} to extract brand name, category, sub-category, industry vertical, and target markets.",
                        deps=context
                    )
                    initial_market_data = initial_result.output
                    self.logger.info(f"Phase 1 complete - Brand: {initial_market_data.brand_name}")

                # Phase 2: Generate research framework
                with logfire.span("phase2.prompt_generation"):
                    framework_prompt = f"""Generate strategic research prompt for:
                    Brand: {initial_market_data.brand_name} | Category: {initial_market_data.category}
                    Sub-Category: {initial_market_data.sub_category} | Markets: {', '.join(initial_market_data.markets)}
                    Website: {website_url}
                    """

                    prompt_result = await self.prompt_generator.run(framework_prompt, deps=context)
                    research_framework = prompt_result.output

                print("✅ 🔗 research_framework: ", research_framework  )
                # Phase 3: Deep research with o3
                with logfire.span("phase3.deep_research") as phase3_span:
                    self.logger.info("Phase 3: Running o3 deep research...")

                    resp = self.openai_client.responses.create(
                        model="o3-deep-research",
                        input=f"Conduct comprehensive strategic research for {initial_market_data.brand_name} following the research framework provided above.",
                        background=True,
                        instructions=research_framework,
                        tools=[{"type": "web_search_preview"}]
                    )

                    # Poll for completion
                    while resp.status in {"queued", "in_progress"}:
                        time.sleep(5)
                        resp = self.openai_client.responses.retrieve(resp.id)

                    phase3_span.set_attribute("status", resp.status)
                    deep_research_output = resp.output_text
                    self.logger.info(f"Phase 3 complete - Status: {resp.status}")

                    return DeepResearchData(
                        brand_name=initial_market_data.brand_name,
                        website_url=website_url,
                        deep_research_output=deep_research_output,
                        category=initial_market_data.category,
                        sub_category=initial_market_data.sub_category,
                        industry_vertical=initial_market_data.industry_vertical,
                        markets=initial_market_data.markets
                    )

            except Exception as e:
                self.logger.error(f"Multi-agent market analysis failed: {str(e)}")
                span.record_exception(e)
                raise
