"""
Brand Identity AI Agent - Infrastructure Layer
Hybrid agent combining Pydantic AI (structured outputs) + DSPy (optimized prompts)
Specialized for brand identity generation tasks
"""
import dspy
from typing import Optional
from pydantic import BaseModel
from pydantic_ai import Agent

from ..core.base_agent import BaseAgent
from application.brand_generation.dtos import BrandIdentityOutput
from common.logging import ApplicationLogger
from common.config import config


class BrandRequest(BaseModel):
    """Input model for brand identity generation"""
    company_name: str
    industry: str
    additional_context: Optional[str] = None


class BrandColorGeneration(dspy.Signature):
    """Generate professional brand colors optimized with DSPy"""
    company_name: str = dspy.InputField(desc="Company name")
    industry: str = dspy.InputField(desc="Industry sector")
    context: str = dspy.InputField(desc="Additional business context")
    
    colors: str = dspy.OutputField(desc="3 professional brand colors as comma-separated list (e.g. 'navy blue, gold, white')")


class BrandTaglineGeneration(dspy.Signature):
    """Generate memorable taglines optimized with DSPy"""
    company_name: str = dspy.InputField(desc="Company name")
    industry: str = dspy.InputField(desc="Industry sector")
    context: str = dspy.InputField(desc="Additional business context")
    
    tagline: str = dspy.OutputField(desc="Memorable tagline under 6 words that captures brand essence")


class BrandIdentityAgent(BaseAgent):
    """
    Specialized Brand Identity AI Agent
    
    Combines the best of both worlds:
    - DSPy: Optimized prompts and chain-of-thought reasoning
    - Pydantic AI: Structured, validated outputs
    
    This agent is specifically designed for brand identity generation
    """
    
    def __init__(self, model: str = "gpt-4o-mini"):
        # Model defined in code, only API key from environment
        self.model_name = model
        self.api_key = config.openai_api_key
        self.logger = ApplicationLogger.get_logger(__name__)
        
        # Initialize both DSPy and Pydantic AI
        self._setup_dspy()
        self._setup_pydantic_ai()
    
    def _setup_dspy(self):
        """Setup DSPy for optimized prompt generation"""
        try:
            # Configure DSPy with API key from environment
            lm = dspy.LM(
                model=f"openai/{self.model_name}", 
                max_tokens=1000,
                api_key=self.api_key
            )
            dspy.configure(lm=lm)
            
            # Initialize DSPy modules with Chain of Thought for better reasoning
            self.color_generator = dspy.ChainOfThought(BrandColorGeneration)
            self.tagline_generator = dspy.ChainOfThought(BrandTaglineGeneration)
            
            self.logger.info("DSPy modules initialized for brand identity generation")
            
        except Exception as e:
            self.logger.warning(f"DSPy initialization failed: {e}")
            # Fallback to basic predictors
            self.color_generator = dspy.Predict(BrandColorGeneration)
            self.tagline_generator = dspy.Predict(BrandTaglineGeneration)
    
    def _setup_pydantic_ai(self):
        """Setup Pydantic AI for structured output validation"""
        try:
            # Brand identity agent with structured output
            self.brand_identity_agent = Agent(
                f'openai:{self.model_name}',
                output_type=BrandIdentityOutput,
                system_prompt="""You are a professional brand identity designer specializing in creating cohesive, market-ready brand identities.

Your expertise includes:
- Color psychology and brand perception
- Industry-appropriate design choices
- Memorable tagline creation
- Professional brand standards

Create brand identities that are:
- Professional and distinctive
- Appropriate for the target industry
- Consistent in style and tone
- Market-ready and memorable

For colors: Provide exactly 3 complementary colors that work together and reflect the industry.
For taglines: Keep under 6 words, make them impactful and easy to remember."""
            )
            
            self.logger.info("Pydantic AI agent initialized for structured brand identity output")
            
        except Exception as e:
            self.logger.error(f"Pydantic AI initialization failed: {e}")
            raise
    
    async def generate_brand_identity(self, request: BrandRequest) -> BrandIdentityOutput:
        """
        Generate complete brand identity using hybrid approach:
        1. DSPy generates optimized colors and tagline with reasoning
        2. Pydantic AI structures and validates the final output
        """
        try:
            self.logger.info(f"Generating brand identity for {request.company_name} in {request.industry}")
            
            # Step 1: Use DSPy for optimized content generation
            context = request.additional_context or f"Professional {request.industry} company"
            
            # Generate colors with DSPy optimization
            colors_result = self.color_generator(
                company_name=request.company_name,
                industry=request.industry,
                context=context
            )
            
            # Generate tagline with DSPy optimization
            tagline_result = self.tagline_generator(
                company_name=request.company_name,
                industry=request.industry,
                context=context
            )
            
            # Step 2: Use Pydantic AI to structure and validate the final output
            final_prompt = f"""
            Create a complete brand identity for {request.company_name}.
            
            Company: {request.company_name}
            Industry: {request.industry}
            Context: {context}
            
            Suggested Colors (from optimization): {colors_result.colors}
            Suggested Tagline (from optimization): {tagline_result.tagline}
            
            Use these suggestions as guidance but ensure the final output is professionally cohesive.
            """
            
            result = await self.brand_identity_agent.run(final_prompt)
            
            self.logger.info(f"Successfully generated brand identity: {result.data.name}")
            return result.data
            
        except Exception as e:
            self.logger.error(f"Error generating brand identity: {e}")
            # Fallback: Create basic brand identity
            return await self._generate_fallback_brand_identity(request)
    
    async def _generate_fallback_brand_identity(self, request: BrandRequest) -> BrandIdentityOutput:
        """Fallback brand identity generation"""
        import uuid
        from datetime import datetime
        
        # Simple fallback colors by industry
        industry_colors = {
            "technology": "blue, white, silver",
            "healthcare": "blue, white, green", 
            "finance": "navy, gold, white",
            "food": "red, orange, white",
            "education": "blue, white, orange",
            "retail": "red, white, black"
        }
        
        # Simple fallback taglines by industry
        industry_taglines = {
            "technology": "Innovation Forward",
            "healthcare": "Care Excellence",
            "finance": "Trust & Growth", 
            "food": "Fresh Quality",
            "education": "Learn & Grow",
            "retail": "Quality Service"
        }
        
        colors = industry_colors.get(request.industry.lower(), "blue, white, gray")
        tagline = industry_taglines.get(request.industry.lower(), "Excellence Delivered")
        
        return BrandIdentityOutput(
            id=uuid.uuid4(),
            name=request.company_name,
            industry=request.industry,
            colors=colors,
            tagline=tagline,
            created_at=datetime.now().isoformat(),
            is_complete=True
        )
    
    async def generate_structured_output(self, prompt: str, output_type: type, **kwargs) -> any:
        """Generate structured output using Pydantic AI"""
        try:
            # Create dynamic agent for the output type
            dynamic_agent = Agent(
                f'openai:{self.model_name}',
                output_type=output_type,
                system_prompt=kwargs.get('system_prompt', "Generate structured response according to the specified format.")
            )
            
            result = await dynamic_agent.run(prompt)
            return result.data
            
        except Exception as e:
            self.logger.error(f"Error generating structured output: {e}")
            raise
    
    async def generate_text(self, prompt: str, **kwargs) -> str:
        """Generate text using DSPy optimization"""
        try:
            class TextGeneration(dspy.Signature):
                prompt: str = dspy.InputField()
                response: str = dspy.OutputField()
            
            text_generator = dspy.ChainOfThought(TextGeneration)
            result = text_generator(prompt=prompt)
            return result.response
            
        except Exception as e:
            self.logger.error(f"Error generating text: {e}")
            raise
    

    
    def get_agent_name(self) -> str:
        """Get the agent name/identifier"""
        return f"BrandIdentityAgent-Hybrid-{self.model_name}"
    
