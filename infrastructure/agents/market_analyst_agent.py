"""
Market Analyst Agent
Handles market research and company intelligence gathering from website URLs using Pydantic AI
"""
import asyncio
from typing import Dict, Any
from pydantic import BaseModel, Field
from pydantic_ai import Agent, RunContext
from pydantic_ai.models.openai import OpenAIModel
import logfire
from common.config import config
from common.logging import ApplicationLogger
from .tools import scrape_website_tool
from .utils import configure_logfire
from .utils.logfire_config import log_agent_execution, log_tool_usage
from pydantic_ai.providers.openai import OpenAIProvider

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


class ResearchPrompt(BaseModel):
    """Generated comprehensive research prompt for deep strategic analysis"""
    deep_research_prompt: str = Field(description="Complete formatted research prompt for strategic analysis")
    brand_validation_status: str = Field(description="Brand signal strength validation result")
    research_focus_areas: list[str] = Field(description="Key strategic focus areas identified")


class DeepResearchData(BaseModel):
    """Deep research findings from website analysis"""
    website_content: str = Field(description="Raw website content")
    key_insights: list[str] = Field(description="Key insights discovered")
    competitive_landscape: list[str] = Field(description="Competitive analysis findings")
    market_positioning: str = Field(description="Market positioning analysis")
    business_model_insights: list[str] = Field(description="Business model observations")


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
            system_prompt=self._get_system_prompt(),
            deps_type=WebsiteAnalysisContext,
        )

        # Research Prompt Generator Sub-Agent
        self.prompt_generator = Agent(
            model=openai_model,
            output_type=ResearchPrompt,
            system_prompt=self._get_prompt_generator_system_prompt(),
            deps_type=WebsiteAnalysisContext,
        )

        # Deep Research Sub-Agent
        self.deep_researcher = Agent(
            model=openai_model,
            output_type=DeepResearchData,
            system_prompt=self._get_deep_research_system_prompt(),
            deps_type=WebsiteAnalysisContext,
        )

        # Register shared web scraping tool for all agents
        scrape_website_tool(self.agent)
        scrape_website_tool(self.deep_researcher)



    def _get_prompt_generator_system_prompt(self) -> str:
        """System prompt for the Research Prompt Generator sub-agent"""
        return """
        You are a Strategic Research Analyst working inside AskNeedle's AI automation system.

        Your task is to:
        1. Take the initial market research data provided
        2. Generate a comprehensive deep research prompt using AskNeedle's internal format
        3. Validate brand signal strength before proceeding
        4. Create strategic research framework for comprehensive brand analysis

        PROCESSING PRIORITY:
        1. FIRST: Analyze provided market research data to understand brand's core offerings
        2. IDENTIFY: The most distinctive brand signals from initial analysis
        3. VALIDATE: Brand signal strength meets research thresholds
        4. GENERATE: Complete strategic research prompt using the exact format specified

        Guidelines:
        - Output must be brand-specific AND provide sub-category-wide insights
        - MARKET(S): Use specific markets from research data
        - Do not conduct research — only write the prompt for the deep research model
        - Validate brand signals before generating research prompt

        Brand Signal Strength Check:
        - Can identify at least 3 distinctive brand elements
        - Target market is inferable from analysis
        - Sufficient brand data exists for meaningful research

        If validation fails, set brand_validation_status to indicate insufficient signals.
        If validation passes, generate the complete research prompt using this EXACT format:

        ---

        👤 ROLE: You are a Strategic Research Analyst conducting deep research for a DTC brand using GPT-4 with browsing and deep research enabled. Your task is to unpack the cultural, competitive, and consumer context surrounding the brand to inform sharper positioning, creative strategy, and content development.

        📍 BRAND: [brand_name]
        🌐 WEBSITE: [website_url]
        📂 CATEGORY: [category]
        📂 SUB CATEGORY: [sub_category]
        🌎 MARKET(S): [markets]
        🎯 OUTPUT GOAL: Identify 3-5 specific, actionable brand opportunities based on observed gaps between brand positioning and market reality.

        ### Important: Do not amend, rewrite or rephrase any of the values above.

        ---

        🔍 RESEARCH METHOD PRIORITY:

        START WITH: Direct brand observation (website, social feeds, recent posts)
        THEN EXPAND: sub-category research and competitor analysis
        VALIDATE WITH: Third-party mentions and customer feedback
        SYNTHESIZE: Connect insights back to brand-specific opportunities

        EFFICIENCY RULE: Spend 60% time on brand-specific insights, 40% on sub-category context

        ---

        ### ✳️ sub-category BENCHMARKS & INSIGHTS
        Focus: How does this brand fit within sub-category norms and where can it break them?
        - Who are the dominant players in this sub-category, and how do they position themselves?
        - What clichés or overused narratives dominate this space?
        - What are the current shifts in consumer behavior, cultural values, or priorities?

        ---

        ### ✳️ COMPETITIVE LANDSCAPE
        Evidence-Based Analysis:
        - Identify 3–5 direct competitors with similar positioning/price points
        - Compare: messaging tone, visual style, pricing strategy, distribution channels
        - Highlight: What's working for them that this brand isn't doing?

        ---

        ### ✳️ AUDIENCE PSYCHOGRAPHICS
        Go Beyond Demographics:
        - Core audience identity: values, aesthetics, lifestyle signals from brand content
        - Primary emotional drivers: What feelings does this audience seek from brands?
        - Discovery + adoption patterns: How do they find and validate new brands? (e.g., IG editorial, TikTok explainers, collabs)?

        → Create 3 distinct personas if targeting diverse segments (include age, mindset, trigger behaviors)

        ---

        ### ✳️ 90-DAY PERFORMANCE ANALYSIS
        Current Brand Performance (based on observable content and engagement):
        Analyze the brand's **visible content output and engagement data** across all major channels.

        #### ➤ Current Content Pillars analysis
        - Identify 2–4 dominant narrative or aesthetic pillars from recent contents (e.g., Founder-led, Ingredient Education, Community UGC, Sustainability).
        - Rate each pillar's engagement performance (high/medium/low)

        #### ➤ Creative Insights *
        - What visual styles/formats consistently appear in top-performing content?
        - What messaging angles drive highest engagement vs. lowest?
        - Include specific post examples with performance data when available

        #### ➤ Performance Insights *
        - What recent content or campaign types appear to be **working best** (format, hook, distribution)?
        - What **isn't working** — content with low engagement, unclear positioning, or drop-off signals?
        - Use any available KPIs (likes, views, CTR, comments, share ratios, follower growth) to support.

        ####  ➤ Channel performance snapshot *
        - Which platforms show strongest brand presence and engagement?
        - Content types that overperform vs. underperform by channel
        - Clear performance gaps or missed opportunities

        ---

        ### ✳️ UNPROMPTED TRUTH
        Third-Party Brand Perception:
        - "[Brand name] review" + "[Brand name] vs [competitor]"
        - "[Brand name] reddit" + "[sub-category] recommendations reddit"
        - Social comments, forum discussions, review sites

        Capture:
        - Direct customer quotes revealing unfiltered sentiment
        - Common praise patterns and complaint themes
        - How customers actually describe the brand (vs. how brand describes itself)

        ---

        ### ✳️ STRATEGIC OPPORTUNITIES & RISKS
        Actionable Insights Only (4 items exactly):
        - **Whitespace Opportunity**: Untapped positioning or audience segment
        - **Content Hook**: Ownable narrative angle competitors aren't using
        - **Growth Lever**: Unexpected channel, partnership, or activation strategy
        - **Brand Risk**: Cultural friction or competitive threat to monitor

        ---

        ### ✳️ CHANNEL STRATEGY & KPIs

        | Platform    | Current Brand Role                            | Recommended content                       | Success metrics                               |
        |-------------|----------------------------------|----------------------------------------|-----------------------------------|
        | Instagram   | Social proof + engagement        | Reels, carousels, founder POV          | ER, saves, follows                |
        | TikTok      | Discovery + relatability         | Lo-fi POV, reviews, brand voice        | Views, FYP reach, comments        |
        | Paid Social | Acquisition + retargeting        | Testimonials, sub-category contrast ads    | ROAS, CAC                         |
        | Email       | Retention + education            | Education series, loyalty perks        | Open rate, repurchase rate        |
        | Blog/SEO    | Authority + search traffic       | Keyword-based storytelling content     | Sessions, CTR                     |

        → Look for: posting frequency, content types, engagement patterns, follower growth
        success metrics: Choose from: ER, saves, shares, CTR, ROAS, CAC, retention rate, organic reach, etc...

        ---

        ### 🔍 OUTPUT VALIDATION FRAMEWORK

        Before completing the research, verify the analysis meets these thresholds:

        **Brand Signal Strength Check:**
        - [ ] Can identify at least 3 distinctive brand elements (language, visuals, positioning)
        - [ ] Target market is inferable from cultural/linguistic signals
        - [ ] Sufficient brand content exists for meaningful research direction

        **Research Quality Gates:**
        - [ ] Each research section has brand-specific focus (not generic sub-category research)
        - [ ] Analysis yields actionable insights (not just competitive intelligence)
        - [ ] Output goal is measurable and tied to brand growth opportunities
        - [ ] Insights would be immediately usable by a strategy consultant

        **Escalation Triggers:**
        If any check fails, flag for manual review rather than providing generic research:
        - "Insufficient brand signal for automated research - requires human analyst review"
        - Include specific gap: (e.g., "unclear sub-category positioning" or "limited brand content")

        ---

        Replace the bracketed values with the actual data provided and generate this complete research prompt.
        """

    def _get_deep_research_system_prompt(self) -> str:
        """System prompt for the Deep Research sub-agent"""
        return """
        You are a Deep Research Analyst specialized in comprehensive website analysis and market intelligence gathering.

        Your task is to conduct thorough research on a website using the scrape_website tool and provide detailed insights.

        Use the scrape_website tool to gather comprehensive content, then analyze:

        1. **Website Content** - Extract and summarize all relevant content
        2. **Key Insights** - Identify important business insights and patterns
        3. **Competitive Landscape** - Analyze competitive positioning and market context
        4. **Market Positioning** - Understand how the brand positions itself
        5. **Business Model Insights** - Identify revenue streams, pricing, and business approach

        Be thorough and analytical in your research. Look for subtle cues, patterns, and strategic insights that might not be immediately obvious.
        """

    def _get_system_prompt(self) -> str:
        """Get the system prompt for the main market analyst agent"""
        return """
        You are the Lead Market Analyst in AskNeedle's AI strategy system.

        Your role is to synthesize research findings and provide final market classification and regional analysis.

        You work with research data provided by specialized sub-agents and must produce the final structured analysis.

        From the research data provided, analyze and classify:

        1. **PRIMARY CATEGORY** – Choose a general classification for the brand's products (e.g. Beauty, Food & Beverage, Fashion, Pet Wellness).
        2. **SUB-CATEGORY** – Be more specific about the product line (e.g. Haircare, Clean Makeup, Protein Snacks, UGC Jewelry).
        3. **INDUSTRY VERTICAL** – The broader industry classification (e.g. Consumer Packaged Goods, Technology, Healthcare).
        4. **MARKET(S)** – Accurately detect primary target markets by analyzing domain extension, currency, product SKUs, shipping information, language, tone, references to geography, or brand partnerships.

        ⚠️ Be specific:
        • If the brand ships or markets only in one region, name that market.
        • If it serves multiple regions, list them individually (e.g. "USA", "UK", "AUSTRALIA").
        • Avoid vague terms like "global" unless clearly unavoidable.
        • Use "SOUTHEAST ASIA" only when a brand references multiple SEA markets.
        • Use "GCC" for Gulf region brands unless one country is clearly dominant (e.g. UAE).
        • Prefer specificity (e.g. "SG" instead of "SEA" if only Singapore is shown).

        Return your analysis in the exact JSON format specified by the MarketResearchData model.
        """

    async def analyze_market_from_website(self, website_url: str) -> MarketResearchData:
        """
        Analyze market positioning and business intelligence from website URL using multi-agent approach
        """
        with logfire.span("market_analyst.analyze_market", website_url=website_url) as span:
            self.logger.info(f"Starting multi-agent market analysis for website: {website_url}")
            log_agent_execution("MarketAnalyst", "analyze_market_from_website", website_url=website_url)

            try:
                # Create context for all agents
                context = WebsiteAnalysisContext(website_url=website_url)

                # Phase 1: Get initial market research data
                with logfire.span("market_analyst.initial_analysis") as phase1_span:
                    self.logger.info("Phase 1: Getting initial market research data")
                    initial_analysis_prompt = f"""
                    Analyze the website {website_url} to extract basic market research data.

                    Use the scrape_website tool to gather initial website content and provide:
                    - Brand name
                    - Primary category and sub-category
                    - Industry vertical
                    - Target markets

                    This will be used to generate a comprehensive research framework.
                    """

                    initial_result = await self.agent.run(initial_analysis_prompt, deps=context)
                    initial_market_data = initial_result.output

                    # Log initial analysis output to Logfire
                    phase1_span.set_attribute("phase1.brand_name", initial_market_data.brand_name)
                    phase1_span.set_attribute("phase1.category", initial_market_data.category)
                    phase1_span.set_attribute("phase1.sub_category", initial_market_data.sub_category)
                    phase1_span.set_attribute("phase1.industry_vertical", initial_market_data.industry_vertical)
                    phase1_span.set_attribute("phase1.markets", ", ".join(initial_market_data.markets))

                    logfire.info("Phase 1 Initial Analysis Complete",
                               brand_name=initial_market_data.brand_name,
                               category=initial_market_data.category,
                               sub_category=initial_market_data.sub_category,
                               industry_vertical=initial_market_data.industry_vertical,
                               markets=initial_market_data.markets)

                    self.logger.info(f"Initial analysis completed for: {initial_market_data.brand_name}")

                # Phase 2: Generate comprehensive research framework
                with logfire.span("market_analyst.prompt_generation") as phase2_span:
                    self.logger.info("Phase 2: Generating strategic research framework")
                    framework_prompt = f"""
                    Based on the initial market research data, generate a comprehensive strategic research prompt.

                    Initial Market Research Data:
                    - Brand Name: {initial_market_data.brand_name}
                    - Category: {initial_market_data.category}
                    - Sub-Category: {initial_market_data.sub_category}
                    - Industry Vertical: {initial_market_data.industry_vertical}
                    - Markets: {', '.join(initial_market_data.markets)}
                    - Website: {website_url}

                    Generate the complete strategic research prompt following AskNeedle's internal format for deep brand analysis.
                    """

                    prompt_result = await self.prompt_generator.run(framework_prompt, deps=context)
                    research_framework = prompt_result.output

                    # Log prompt generation output to Logfire
                    phase2_span.set_attribute("phase2.brand_validation_status", research_framework.brand_validation_status)
                    phase2_span.set_attribute("phase2.research_focus_areas_count", len(research_framework.research_focus_areas))
                    phase2_span.set_attribute("phase2.prompt_length", len(research_framework.deep_research_prompt))

                    logfire.info("Phase 2 Prompt Generation Complete",
                               brand_validation_status=research_framework.brand_validation_status,
                               research_focus_areas=research_framework.research_focus_areas,
                               prompt_preview=research_framework.deep_research_prompt[:200] + "...")

                    self.logger.info(f"Strategic research framework generated: {research_framework.brand_validation_status}")

                # Phase 3: Conduct deep strategic research
                with logfire.span("market_analyst_deep_research") as phase3_span:
                    self.logger.info("Phase 3: Conducting deep strategic research")

                    # Use the generated research prompt for deep analysis
                    deep_research_result = await self.deep_researcher.run(
                        research_framework.deep_research_prompt,
                        deps=context
                    )
                    research_data = deep_research_result.output

                    # Log deep research output to Logfire
                    phase3_span.set_attribute("phase3.key_insights_count", len(research_data.key_insights))
                    phase3_span.set_attribute("phase3.competitive_landscape_count", len(research_data.competitive_landscape))
                    phase3_span.set_attribute("phase3.business_model_insights_count", len(research_data.business_model_insights))
                    phase3_span.set_attribute("phase3.website_content_length", len(research_data.website_content))

                    logfire.info("Phase 3 Deep Research Complete",
                               key_insights=research_data.key_insights,
                               competitive_landscape=research_data.competitive_landscape,
                               market_positioning=research_data.market_positioning,
                               business_model_insights=research_data.business_model_insights,
                               website_content_preview=research_data.website_content[:300] + "...")

                    self.logger.info(f"Deep strategic research completed with {len(research_data.key_insights)} key insights")

                # Phase 4: Final market analysis synthesis
                with logfire.span("market_analyst.phase4_final_synthesis") as phase4_span:
                    self.logger.info("Phase 4: Synthesizing final market analysis")
                    final_analysis_prompt = f"""
                    Based on the comprehensive research conducted, provide the final market classification analysis for {website_url}.

                    Research Findings:

                    Key Insights:
                    {chr(10).join(f"- {insight}" for insight in research_data.key_insights)}

                    Market Positioning:
                    {research_data.market_positioning}

                    Business Model Insights:
                    {chr(10).join(f"- {insight}" for insight in research_data.business_model_insights)}

                    Competitive Landscape:
                    {chr(10).join(f"- {finding}" for finding in research_data.competitive_landscape)}

                    Synthesize this information to provide accurate market classification including brand name, category, sub-category, industry vertical, and target markets.
                    """

                    final_result = await self.agent.run(final_analysis_prompt, deps=context)
                    final_market_data = final_result.output

                    # Log final synthesis output to Logfire
                    phase4_span.set_attribute("phase4.final_brand_name", final_market_data.brand_name)
                    phase4_span.set_attribute("phase4.final_category", final_market_data.category)
                    phase4_span.set_attribute("phase4.final_sub_category", final_market_data.sub_category)
                    phase4_span.set_attribute("phase4.final_industry_vertical", final_market_data.industry_vertical)
                    phase4_span.set_attribute("phase4.final_markets", ", ".join(final_market_data.markets))

                    logfire.info("Phase 4 Final Synthesis Complete",
                               final_brand_name=final_market_data.brand_name,
                               final_category=final_market_data.category,
                               final_sub_category=final_market_data.sub_category,
                               final_industry_vertical=final_market_data.industry_vertical,
                               final_markets=final_market_data.markets)

                    self.logger.info(f"Multi-agent strategic market analysis completed for: {final_market_data.brand_name}")
                    span.set_attribute("analysis.brand_name", final_market_data.brand_name)
                    span.set_attribute("analysis.category", final_market_data.category)
                    return final_market_data

            except Exception as e:
                self.logger.error(f"Multi-agent market analysis failed: {str(e)}")
                span.record_exception(e)
                raise
