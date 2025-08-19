"""
Brand Identity AI Agent - Infrastructure Layer
Hybrid agent combining Pydantic AI (structured outputs) + DSPy (optimized prompts)
Specialized for brand identity generation tasks
"""
import dspy
from typing import Optional
from pydantic import BaseModel
from pydantic_ai import Agent
from pydantic_ai.models.openai import OpenAIModel
try:
    from pydantic_ai.models.anthropic import AnthropicModel
    from pydantic_ai.models.fallback import FallbackModel
    ANTHROPIC_AVAILABLE = True
except ImportError:
    AnthropicModel = None
    FallbackModel = None
    ANTHROPIC_AVAILABLE = False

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
    
    def __init__(self, model: str = "gpt-4o-mini", anthropic_model: str = "claude-3-5-sonnet-latest"):
        # Model configuration
        self.model_name = model
        self.anthropic_model_name = anthropic_model
        self.openai_api_key = config.openai_api_key
        self.anthropic_api_key = config.anthropic_api_key
        self.logger = ApplicationLogger.get_logger(__name__)
        
        # Initialize both DSPy and Pydantic AI
        self._setup_dspy()
        self._setup_pydantic_ai()
    
    def _setup_dspy(self):
        """Setup DSPy for optimized prompt generation with fallback support"""
        try:
            # Primary OpenAI language model
            primary_lm = dspy.LM(
                model=f"openai/{self.model_name}", 
                max_tokens=1000
            )
            
            # Setup fallback language model if Anthropic is available
            if ANTHROPIC_AVAILABLE and self.anthropic_api_key:
                fallback_lm = dspy.LM(
                    model=f"anthropic/{self.anthropic_model_name}",
                    max_tokens=1000
                )
                # Store both for potential manual fallback
                self.primary_lm = primary_lm
                self.fallback_lm = fallback_lm
                self.logger.info(f"DSPy fallback models configured: {self.model_name} -> {self.anthropic_model_name}")
            else:
                self.primary_lm = primary_lm
                self.fallback_lm = None
                if not ANTHROPIC_AVAILABLE:
                    self.logger.warning("DSPy fallback disabled - Anthropic not available")
            
            # Configure primary model
            dspy.configure(lm=primary_lm)
            
            # Initialize DSPy modules with Chain of Thought for better reasoning
            self.color_generator = dspy.ChainOfThought(BrandColorGeneration)
            self.tagline_generator = dspy.ChainOfThought(BrandTaglineGeneration)
            
            self.logger.info("DSPy modules initialized for brand identity generation")
            
        except Exception as e:
            self.logger.warning(f"DSPy initialization failed: {e}")
            # Fallback to basic predictors
            self.color_generator = dspy.Predict(BrandColorGeneration)
            self.tagline_generator = dspy.Predict(BrandTaglineGeneration)
    
    def _try_dspy_with_fallback(self, generator, **kwargs):
        """Try DSPy generation with fallback to Anthropic model if available"""
        try:
            # Try primary model first
            return generator(**kwargs)
        except Exception as e:
            if self.fallback_lm:
                self.logger.warning(f"Primary DSPy model failed: {e}, trying fallback")
                try:
                    # Temporarily switch to fallback model
                    original_lm = dspy.settings.lm
                    dspy.configure(lm=self.fallback_lm)
                    result = generator(**kwargs)
                    # Switch back to primary
                    dspy.configure(lm=original_lm)
                    return result
                except Exception as fallback_error:
                    self.logger.error(f"Fallback DSPy model also failed: {fallback_error}")
                    # Switch back to primary
                    dspy.configure(lm=original_lm)
                    raise
            else:
                raise
    
    def _setup_pydantic_ai(self):
        """Setup Pydantic AI for structured output validation with fallback support"""
        try:
            # Create models with fallback if Anthropic is available
            if ANTHROPIC_AVAILABLE and self.anthropic_api_key:
                # Primary OpenAI model
                openai_model = OpenAIModel(self.model_name)
                # Fallback Anthropic model
                anthropic_model = AnthropicModel(self.anthropic_model_name)
                # Create fallback model (tries OpenAI first, then Anthropic)
                model = FallbackModel(openai_model, anthropic_model)
                self.logger.info(f"Initialized fallback model: {self.model_name} -> {self.anthropic_model_name}")
            else:
                # Use only OpenAI if Anthropic is not available
                model = f'openai:{self.model_name}'
                if not ANTHROPIC_AVAILABLE:
                    self.logger.warning("Anthropic not available - install with: poetry add anthropic")
                self.logger.info(f"Initialized single model: {self.model_name}")
            
            # Brand identity agent with structured output
            self.brand_identity_agent = Agent(
                model,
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
            
            # Generate colors with DSPy optimization and fallback
            colors_result = self._try_dspy_with_fallback(
                self.color_generator,
                company_name=request.company_name,
                industry=request.industry,
                context=context
            )
            
            # Generate tagline with DSPy optimization and fallback
            tagline_result = self._try_dspy_with_fallback(
                self.tagline_generator,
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
            
            self.logger.info(f"Successfully generated brand identity: {result.output.name}")
            return result.output
            
        except Exception as e:
            self.logger.error(f"Error generating brand identity: {e}")
            raise
    

    
    async def generate_structured_output(self, prompt: str, output_type: type, **kwargs) -> any:
        """Generate structured output using Pydantic AI with fallback support"""
        try:
            # Create model for dynamic agent with fallback if available
            if ANTHROPIC_AVAILABLE and self.anthropic_api_key:
                openai_model = OpenAIModel(self.model_name)
                anthropic_model = AnthropicModel(self.anthropic_model_name)
                model = FallbackModel(openai_model, anthropic_model)
            else:
                model = f'openai:{self.model_name}'
            
            # Create dynamic agent for the output type
            dynamic_agent = Agent(
                model,
                output_type=output_type,
                system_prompt=kwargs.get('system_prompt', "Generate structured response according to the specified format.")
            )
            
            result = await dynamic_agent.run(prompt)
            return result.output
            
        except Exception as e:
            self.logger.error(f"Error generating structured output: {e}")
            raise
    
    async def generate_text(self, prompt: str, **kwargs) -> str:
        """Generate text using DSPy optimization with fallback support"""
        try:
            class TextGeneration(dspy.Signature):
                prompt: str = dspy.InputField()
                response: str = dspy.OutputField()
            
            text_generator = dspy.ChainOfThought(TextGeneration)
            result = self._try_dspy_with_fallback(text_generator, prompt=prompt)
            return result.response
            
        except Exception as e:
            self.logger.error(f"Error generating text: {e}")
            raise
    

    
    def get_agent_name(self) -> str:
        """Get the agent name/identifier"""
        return f"BrandIdentityAgent-Hybrid-{self.model_name}"
    
