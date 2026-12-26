"""
Grok 4 AI Market Analysis Client - UPDATED JULY 2025
===================================================
Enhanced AI client optimized specifically for Grok 4 with advanced market analysis
"""

import asyncio
import json
import httpx
import logging
from typing import Dict, List, Any, Optional, Union, Literal
from datetime import datetime
from dataclasses import dataclass, field
from enum import Enum
import os
from decimal import Decimal

# Grok 4 optimized client
try:
    import openai
    from openai import AsyncOpenAI
    OPENAI_AVAILABLE = True
except ImportError:
    OPENAI_AVAILABLE = False

# Backup AI providers (optional)
try:
    import anthropic
    from anthropic import AsyncAnthropic
    ANTHROPIC_AVAILABLE = True
except ImportError:
    ANTHROPIC_AVAILABLE = False

try:
    import google.generativeai as genai
    GOOGLE_AVAILABLE = True
except ImportError:
    GOOGLE_AVAILABLE = False

from config import config
from utils.logger import setup_logger


class AIProvider(Enum):
    """AI Provider options with Grok 4 as primary"""
    GROK4 = "grok4"          # Primary - X.AI Grok 4
    ANTHROPIC = "anthropic"   # Backup - Claude
    GOOGLE = "google"        # Backup - Gemini
    OPENAI = "openai"        # Backup - GPT


class AnalysisType(Enum):
    """Market analysis types"""
    TECHNICAL = "technical"
    FUNDAMENTAL = "fundamental"
    SENTIMENT = "sentiment"
    COMPREHENSIVE = "comprehensive"
    RISK_ASSESSMENT = "risk_assessment"
    PORTFOLIO_OPTIMIZATION = "portfolio_optimization"


@dataclass
class MarketAnalysisRequest:
    """Request for market analysis optimized for Grok 4"""
    symbols: List[str]
    timeframe: str = "1h"
    analysis_type: AnalysisType = AnalysisType.COMPREHENSIVE
    include_sentiment: bool = True
    include_technical: bool = True
    include_news_impact: bool = True
    include_risk_metrics: bool = True
    max_tokens: int = 4000
    
    def to_grok4_prompt(self) -> str:
        """Convert to Grok 4 optimized prompt"""
        prompt = f"""Analyze the cryptocurrency market for: {', '.join(self.symbols)}

ANALYSIS PARAMETERS:
- Timeframe: {self.timeframe}
- Analysis Type: {self.analysis_type.value}
- Include Sentiment: {self.include_sentiment}
- Include Technical: {self.include_technical}
- Include News Impact: {self.include_news_impact}
- Include Risk Metrics: {self.include_risk_metrics}

GROK 4 ENHANCED ANALYSIS REQUEST:
Please provide a comprehensive analysis using your advanced reasoning capabilities. Focus on:

1. TECHNICAL ANALYSIS (if enabled):
   - Price trends and patterns
   - Support and resistance levels
   - Volume analysis
   - Momentum indicators
   - Moving averages

2. MARKET SENTIMENT (if enabled):
   - Social media sentiment
   - News sentiment analysis
   - Market fear/greed index
   - Institutional sentiment

3. FUNDAMENTAL ANALYSIS:
   - Project fundamentals
   - Market cap analysis
   - Trading volume trends
   - Network activity

4. RISK ASSESSMENT (if enabled):
   - Volatility analysis
   - Correlation risks
   - Market risks
   - Liquidity risks

5. TRADING RECOMMENDATIONS:
   - Entry/exit points
   - Position sizing
   - Risk management
   - Portfolio allocation

Provide specific, actionable insights with confidence levels for each recommendation.
Current date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} UTC
"""
        return prompt


@dataclass
class MarketAnalysisResponse:
    """Response from market analysis"""
    success: bool
    provider: AIProvider
    symbols: List[str]
    analysis: Dict[str, Any]
    recommendations: List[Dict[str, Any]]
    risk_metrics: Dict[str, float]
    confidence_score: float
    timestamp: datetime
    processing_time_ms: int
    
    def get_summary(self) -> str:
        """Get formatted summary"""
        if not self.success:
            return "Analysis failed"
        
        summary = f"Grok 4 Analysis for {', '.join(self.symbols)}\n"
        summary += f"Confidence: {self.confidence_score:.1%}\n"
        summary += f"Processed in: {self.processing_time_ms}ms\n\n"
        
        for rec in self.recommendations:
            summary += f"• {rec.get('action', 'N/A')}: {rec.get('reasoning', 'N/A')}\n"
        
        return summary


class Grok4MarketAnalyzer:
    """Grok 4 optimized market analysis client - July 2025"""
    
    def __init__(self, preferred_provider: AIProvider = AIProvider.GROK4):
        self.logger = setup_logger(self.__class__.__name__)
        self.preferred_provider = preferred_provider
        
        # Initialize Grok 4 client (via OpenAI API format)
        self.grok4_client: Optional[AsyncOpenAI] = None
        self.anthropic_client: Optional[AsyncAnthropic] = None
        self.google_client: Optional[Any] = None
        
        # Performance tracking
        self.request_count = 0
        self.success_count = 0
        self.total_processing_time = 0
        
        # Initialize clients
        asyncio.create_task(self.initialize())

    async def initialize(self) -> bool:
        """Initialize Grok 4 and backup AI clients"""
        try:
            # Grok 4 via X.AI API (OpenAI compatible)
            if OPENAI_AVAILABLE and hasattr(config, 'xai_api_key'):
                self.grok4_client = AsyncOpenAI(
                    api_key=config.xai_api_key if hasattr(config, 'xai_api_key') else config.get('xai_api_key', ''),
                    base_url="https://api.x.ai/v1"  # X.AI endpoint for Grok 4
                )
                self.logger.info("✅ Grok 4 client initialized")
            
            # Backup providers
            if ANTHROPIC_AVAILABLE and hasattr(config, 'anthropic_api_key'):
                anthropic_key = getattr(config, 'anthropic_api_key', None)
                if anthropic_key:
                    if hasattr(anthropic_key, 'get_secret_value'):
                        anthropic_key = anthropic_key.get_secret_value()
                    self.anthropic_client = AsyncAnthropic(api_key=anthropic_key)
                    self.logger.info("✅ Anthropic backup initialized")
            
            if GOOGLE_AVAILABLE and hasattr(config, 'google_api_key'):
                google_key = getattr(config, 'google_api_key', None)
                if google_key:
                    if hasattr(google_key, 'get_secret_value'):
                        google_key = google_key.get_secret_value()
                    genai.configure(api_key=google_key)
                    self.google_client = genai.GenerativeModel('gemini-pro')
                    self.logger.info("✅ Google Gemini backup initialized")
            
            return True
            
        except Exception as e:
            self.logger.error(f"❌ Failed to initialize AI clients: {e}")
            return False

    async def analyze_market(self, request: MarketAnalysisRequest) -> MarketAnalysisResponse:
        """Analyze market using Grok 4 with fallback providers"""
        start_time = datetime.now()
        self.request_count += 1
        
        # Try providers in order: Grok 4 -> Anthropic -> Google
        providers_to_try = [
            (AIProvider.GROK4, self._analyze_with_grok4),
            (AIProvider.ANTHROPIC, self._analyze_with_anthropic),
            (AIProvider.GOOGLE, self._analyze_with_google)
        ]
        
        for provider, analyze_func in providers_to_try:
            try:
                result = await analyze_func(request)
                if result.success:
                    processing_time = int((datetime.now() - start_time).total_seconds() * 1000)
                    result.processing_time_ms = processing_time
                    result.timestamp = datetime.now()
                    
                    self.success_count += 1
                    self.total_processing_time += processing_time
                    
                    self.logger.info(f"✅ Analysis completed with {provider.value} in {processing_time}ms")
                    return result
                    
            except Exception as e:
                self.logger.warning(f"⚠️ {provider.value} failed: {e}")
                continue
        
        # All providers failed
        self.logger.error("❌ All AI providers failed")
        return MarketAnalysisResponse(
            success=False,
            provider=AIProvider.GROK4,
            symbols=request.symbols,
            analysis={},
            recommendations=[],
            risk_metrics={},
            confidence_score=0.0,
            timestamp=datetime.now(),
            processing_time_ms=int((datetime.now() - start_time).total_seconds() * 1000)
        )

    async def _analyze_with_grok4(self, request: MarketAnalysisRequest) -> MarketAnalysisResponse:
        """Analyze using Grok 4 specifically"""
        if not self.grok4_client:
            raise Exception("Grok 4 client not initialized")
        
        prompt = request.to_grok4_prompt()
        
        response = await self.grok4_client.chat.completions.create(
            model="grok-beta",  # Grok 4 model
            messages=[
                {
                    "role": "system",
                    "content": """You are Grok 4, an advanced AI assistant specialized in cryptocurrency market analysis. 
                    You have access to real-time data and advanced reasoning capabilities. 
                    Provide detailed, actionable insights with specific confidence levels.
                    Focus on practical trading recommendations based on comprehensive analysis.
                    Always include risk assessment and position sizing recommendations.
                    Current date: July 15, 2025"""
                },
                {
                    "role": "user", 
                    "content": prompt
                }
            ],
            max_tokens=request.max_tokens,
            temperature=0.1  # Low temperature for more consistent analysis
        )
        
        analysis_text = response.choices[0].message.content
        
        # Parse Grok 4 response into structured format
        parsed_analysis = self._parse_grok4_response(analysis_text, request.symbols)
        
        return MarketAnalysisResponse(
            success=True,
            provider=AIProvider.GROK4,
            symbols=request.symbols,
            analysis=parsed_analysis['analysis'],
            recommendations=parsed_analysis['recommendations'],
            risk_metrics=parsed_analysis['risk_metrics'],
            confidence_score=parsed_analysis['confidence_score'],
            timestamp=datetime.now(),
            processing_time_ms=0  # Will be set by caller
        )

    async def _analyze_with_anthropic(self, request: MarketAnalysisRequest) -> MarketAnalysisResponse:
        """Backup analysis using Claude"""
        if not self.anthropic_client:
            raise Exception("Anthropic client not initialized")
        
        prompt = request.to_grok4_prompt()
        
        response = await self.anthropic_client.messages.create(
            model="claude-3-sonnet-20240229",
            max_tokens=request.max_tokens,
            messages=[{
                "role": "user",
                "content": prompt
            }]
        )
        
        analysis_text = response.content[0].text
        parsed_analysis = self._parse_ai_response(analysis_text, request.symbols)
        
        return MarketAnalysisResponse(
            success=True,
            provider=AIProvider.ANTHROPIC,
            symbols=request.symbols,
            analysis=parsed_analysis['analysis'],
            recommendations=parsed_analysis['recommendations'],
            risk_metrics=parsed_analysis['risk_metrics'],
            confidence_score=parsed_analysis['confidence_score'],
            timestamp=datetime.now(),
            processing_time_ms=0
        )

    async def _analyze_with_google(self, request: MarketAnalysisRequest) -> MarketAnalysisResponse:
        """Backup analysis using Gemini"""
        if not self.google_client:
            raise Exception("Google client not initialized")
        
        prompt = request.to_grok4_prompt()
        response = await self.google_client.generate_content_async(prompt)
        
        analysis_text = response.text
        parsed_analysis = self._parse_ai_response(analysis_text, request.symbols)
        
        return MarketAnalysisResponse(
            success=True,
            provider=AIProvider.GOOGLE,
            symbols=request.symbols,
            analysis=parsed_analysis['analysis'],
            recommendations=parsed_analysis['recommendations'],
            risk_metrics=parsed_analysis['risk_metrics'],
            confidence_score=parsed_analysis['confidence_score'],
            timestamp=datetime.now(),
            processing_time_ms=0
        )

    def _parse_grok4_response(self, response_text: str, symbols: List[str]) -> Dict[str, Any]:
        """Parse Grok 4 specific response format"""
        try:
            # Enhanced parsing for Grok 4's structured output
            analysis = {
                'raw_response': response_text,
                'symbols_analyzed': symbols,
                'analysis_date': datetime.now().isoformat()
            }
            
            # Extract key sections
            sections = {
                'technical': self._extract_section(response_text, 'TECHNICAL ANALYSIS'),
                'sentiment': self._extract_section(response_text, 'MARKET SENTIMENT'),
                'fundamental': self._extract_section(response_text, 'FUNDAMENTAL ANALYSIS'),
                'risk': self._extract_section(response_text, 'RISK ASSESSMENT'),
                'recommendations': self._extract_section(response_text, 'TRADING RECOMMENDATIONS')
            }
            
            analysis.update(sections)
            
            # Extract specific recommendations
            recommendations = self._extract_recommendations(response_text)
            
            # Extract risk metrics
            risk_metrics = self._extract_risk_metrics(response_text)
            
            # Calculate confidence score based on response quality
            confidence_score = self._calculate_confidence(response_text, len(recommendations))
            
            return {
                'analysis': analysis,
                'recommendations': recommendations,
                'risk_metrics': risk_metrics,
                'confidence_score': confidence_score
            }
            
        except Exception as e:
            self.logger.error(f"❌ Error parsing Grok 4 response: {e}")
            return {
                'analysis': {'raw_response': response_text, 'error': str(e)},
                'recommendations': [],
                'risk_metrics': {},
                'confidence_score': 0.3
            }

    def _parse_ai_response(self, response_text: str, symbols: List[str]) -> Dict[str, Any]:
        """Generic AI response parser for backup providers"""
        analysis = {
            'raw_response': response_text,
            'symbols_analyzed': symbols,
            'analysis_date': datetime.now().isoformat()
        }
        
        recommendations = self._extract_recommendations(response_text)
        risk_metrics = self._extract_risk_metrics(response_text)
        confidence_score = self._calculate_confidence(response_text, len(recommendations))
        
        return {
            'analysis': analysis,
            'recommendations': recommendations,
            'risk_metrics': risk_metrics,
            'confidence_score': confidence_score
        }

    def _extract_section(self, text: str, section_name: str) -> str:
        """Extract specific section from AI response"""
        try:
            # Look for section headers and extract content
            lines = text.split('\n')
            in_section = False
            section_content = []
            
            for line in lines:
                if section_name.lower() in line.lower():
                    in_section = True
                    continue
                elif in_section and any(header in line.upper() for header in ['ANALYSIS', 'ASSESSMENT', 'RECOMMENDATIONS']):
                    if not section_name.lower() in line.lower():
                        break
                elif in_section:
                    section_content.append(line)
            
            return '\n'.join(section_content).strip()
            
        except Exception:
            return ""

    def _extract_recommendations(self, text: str) -> List[Dict[str, Any]]:
        """Extract trading recommendations from AI response"""
        recommendations = []
        
        try:
            # Look for common recommendation patterns
            lines = text.split('\n')
            
            for line in lines:
                lower_line = line.lower()
                if any(action in lower_line for action in ['buy', 'sell', 'hold', 'long', 'short']):
                    # Extract action and reasoning
                    action = "HOLD"  # default
                    if 'buy' in lower_line or 'long' in lower_line:
                        action = "BUY"
                    elif 'sell' in lower_line or 'short' in lower_line:
                        action = "SELL"
                    
                    recommendations.append({
                        'action': action,
                        'reasoning': line.strip(),
                        'confidence': self._extract_confidence_from_line(line)
                    })
            
            return recommendations[:5]  # Limit to top 5 recommendations
            
        except Exception:
            return []

    def _extract_risk_metrics(self, text: str) -> Dict[str, float]:
        """Extract risk metrics from AI response"""
        risk_metrics = {
            'volatility_risk': 0.5,
            'liquidity_risk': 0.3,
            'market_risk': 0.4,
            'correlation_risk': 0.3
        }
        
        try:
            # Look for specific risk mentions and extract values
            lower_text = text.lower()
            
            if 'high volatility' in lower_text or 'volatile' in lower_text:
                risk_metrics['volatility_risk'] = 0.8
            elif 'low volatility' in lower_text or 'stable' in lower_text:
                risk_metrics['volatility_risk'] = 0.2
            
            if 'illiquid' in lower_text or 'low liquidity' in lower_text:
                risk_metrics['liquidity_risk'] = 0.8
            elif 'high liquidity' in lower_text:
                risk_metrics['liquidity_risk'] = 0.2
            
            return risk_metrics
            
        except Exception:
            return risk_metrics

    def _extract_confidence_from_line(self, line: str) -> float:
        """Extract confidence level from a recommendation line"""
        lower_line = line.lower()
        
        if any(word in lower_line for word in ['strong', 'confident', 'certain']):
            return 0.9
        elif any(word in lower_line for word in ['likely', 'probable']):
            return 0.7
        elif any(word in lower_line for word in ['possible', 'maybe']):
            return 0.5
        elif any(word in lower_line for word in ['uncertain', 'unclear']):
            return 0.3
        else:
            return 0.6  # default

    def _calculate_confidence(self, response_text: str, num_recommendations: int) -> float:
        """Calculate overall confidence score for the analysis"""
        base_confidence = 0.5
        
        # Boost confidence based on response quality indicators
        quality_indicators = [
            'technical analysis',
            'support level',
            'resistance level',
            'moving average',
            'volume',
            'momentum',
            'trend',
            'risk'
        ]
        
        found_indicators = sum(1 for indicator in quality_indicators 
                             if indicator in response_text.lower())
        
        # Calculate confidence (0.0 to 1.0)
        confidence = base_confidence + (found_indicators * 0.05) + (num_recommendations * 0.02)
        
        return min(confidence, 0.95)  # Cap at 95%

    async def health_check(self) -> Dict[str, Any]:
        """Check health of all AI providers"""
        health_status = {
            'grok4': False,
            'anthropic': False,
            'google': False,
            'timestamp': datetime.now().isoformat(),
            'performance_stats': {
                'total_requests': self.request_count,
                'successful_requests': self.success_count,
                'success_rate': (self.success_count / max(self.request_count, 1)) * 100,
                'avg_processing_time_ms': self.total_processing_time / max(self.success_count, 1)
            }
        }
        
        # Test Grok 4
        try:
            if self.grok4_client:
                test_request = MarketAnalysisRequest(
                    symbols=["BTCUSDT"],
                    analysis_type=AnalysisType.TECHNICAL,
                    max_tokens=100
                )
                result = await self._analyze_with_grok4(test_request)
                health_status['grok4'] = result.success
        except Exception as e:
            self.logger.warning(f"Grok 4 health check failed: {e}")
        
        # Test other providers similarly...
        
        return health_status

    def get_statistics(self) -> Dict[str, Any]:
        """Get usage statistics"""
        return {
            'total_requests': self.request_count,
            'successful_requests': self.success_count,
            'success_rate': (self.success_count / max(self.request_count, 1)) * 100,
            'avg_processing_time_ms': self.total_processing_time / max(self.success_count, 1),
            'preferred_provider': self.preferred_provider.value,
            'last_updated': datetime.now().isoformat()
        }


# Legacy compatibility - Updated for Grok 4
class GeminiClient(Grok4MarketAnalyzer):
    """Legacy compatibility wrapper - now uses Grok 4"""
    
    def __init__(self):
        super().__init__(preferred_provider=AIProvider.GROK4)
        self.logger.warning("⚠️ Using legacy GeminiClient wrapper. This now uses Grok 4 instead of Gemini.")

    async def analyze_market(self, symbols: List[str], timeframe: str = "1h") -> Dict[str, Any]:
        """Legacy method - converts to new format"""
        request = MarketAnalysisRequest(
            symbols=symbols,
            timeframe=timeframe,
            analysis_type=AnalysisType.COMPREHENSIVE
        )
        
        response = await super().analyze_market(request)
        
        # Convert to legacy format
        return {
            'success': response.success,
            'analysis': response.analysis.get('raw_response', ''),
            'recommendations': response.recommendations,
            'confidence': response.confidence_score,
            'provider': response.provider.value,
            'timestamp': response.timestamp.isoformat()
        }


# Modern client instance for July 2025
grok4_client = Grok4MarketAnalyzer(preferred_provider=AIProvider.GROK4) 