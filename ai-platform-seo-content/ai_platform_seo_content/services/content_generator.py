import openai
import re
import json
from typing import Dict, Any, List, Optional, Tuple
import textstat
from collections import Counter

from ai_platform_seo_content.config.settings import config
from ai_platform_seo_content.schemas.content import (
    KeywordAnalysis,
    InternalLinkSuggestion,
    ExternalLinkSuggestion,
    QualityMetrics,
    ContentOutline,
)
from api_common.api.logger import logger


class ContentGenerator:
    """Service for generating SEO-optimized content using AI"""

    def __init__(self):
        if config.openai.api_key:
            openai.api_key = config.openai.api_key
        self.model = config.openai.model
        self.max_tokens = config.openai.max_tokens
        self.temperature = config.openai.temperature

    async def generate_article(
        self,
        topic: str,
        outline: Dict[str, Any],
        serp_analysis: Dict[str, Any],
        target_word_count: int = 1500,
    ) -> Dict[str, Any]:
        """Generate complete SEO-optimized article"""

        try:
            # Generate title and meta description
            title = await self._generate_title(topic, serp_analysis)
            meta_description = await self._generate_meta_description(title, topic)

            # Generate article content
            content = await self._generate_content(
                topic, outline, serp_analysis, target_word_count
            )

            # Generate keyword analysis
            keywords_analysis = self._analyze_keywords(content, topic, serp_analysis)

            # Generate linking suggestions
            internal_links = self._generate_internal_links(content, topic)
            external_links = self._generate_external_links(content, topic)

            # Calculate quality metrics
            quality_metrics = self._calculate_quality_metrics(
                content, title, keywords_analysis
            )

            return {
                "title": title,
                "meta_description": meta_description,
                "content": content,
                "keywords_analysis": keywords_analysis,
                "internal_links": internal_links,
                "external_links": external_links,
                "quality_metrics": quality_metrics,
            }

        except Exception as e:
            logger.error(f"Error generating article: {str(e)}")
            raise

    async def _generate_title(self, topic: str, serp_analysis: Dict[str, Any]) -> str:
        """Generate SEO-optimized title"""

        if not config.openai.api_key:
            # Fallback title generation
            return f"The Complete Guide to {topic.title()} in 2025"

        common_keywords = serp_analysis.get("common_keywords", {})
        top_keywords = list(common_keywords.keys())[:5]

        prompt = f"""
        Generate an SEO-optimized title for an article about "{topic}".
        
        Consider these trending keywords from top-ranking content: {", ".join(top_keywords)}
        
        Requirements:
        - 50-60 characters long
        - Include the main topic
        - Be compelling and click-worthy
        - Include current year (2025) if relevant
        - Follow successful patterns from top-ranking content
        
        Generate 3 title options and return only the best one.
        """

        try:
            response = await self._call_openai(prompt, max_tokens=100)
            title = response.strip().split("\n")[0]

            # Clean up the title
            title = re.sub(r"^[\d\.\-\*\s]*", "", title)  # Remove numbering
            title = title.strip("\"'")  # Remove quotes

            return title[:60]  # Ensure length limit

        except Exception as e:
            logger.error(f"Error generating title: {str(e)}")
            return f"The Complete Guide to {topic.title()} in 2025"

    async def _generate_meta_description(self, title: str, topic: str) -> str:
        """Generate SEO-optimized meta description"""

        if not config.openai.api_key:
            return f"Discover everything you need to know about {topic}. Complete guide with expert insights, best practices, and actionable tips."

        prompt = f"""
        Generate an SEO-optimized meta description for an article with title: "{title}"
        Topic: {topic}
        
        Requirements:
        - 150-160 characters long
        - Compelling and descriptive
        - Include main keyword
        - Include a call to action
        - Accurately describe the content
        
        Return only the meta description.
        """

        try:
            response = await self._call_openai(prompt, max_tokens=100)
            meta_desc = response.strip()
            return meta_desc[:160]

        except Exception as e:
            logger.error(f"Error generating meta description: {str(e)}")
            return f"Discover everything you need to know about {topic}. Complete guide with expert insights, best practices, and actionable tips."

    async def _generate_content(
        self,
        topic: str,
        outline: Dict[str, Any],
        serp_analysis: Dict[str, Any],
        target_word_count: int,
    ) -> str:
        """Generate the main article content"""

        if not config.openai.api_key:
            return self._generate_mock_content(topic, outline, target_word_count)

        sections = outline.get("sections", [])
        common_keywords = serp_analysis.get("common_keywords", {})

        content_parts = []

        # Generate introduction
        intro_prompt = f"""
        Write an engaging introduction for an article about "{topic}".
        
        Requirements:
        - 150-200 words
        - Hook the reader immediately
        - Include the main keyword "{topic}" naturally
        - Preview what the article will cover
        - Professional but accessible tone
        
        Context from top-ranking content: {json.dumps(serp_analysis.get("snippet_insights", {}), indent=2)}
        """

        try:
            intro = await self._call_openai(intro_prompt, max_tokens=300)
            content_parts.append(intro.strip())
        except Exception as e:
            logger.error(f"Error generating introduction: {str(e)}")
            content_parts.append(
                f"In today's digital landscape, understanding {topic} has become crucial for success. This comprehensive guide will walk you through everything you need to know."
            )

        # Generate content for each section
        words_per_section = (target_word_count - 200) // len(
            sections
        )  # Reserve 200 for intro

        for section in sections:
            section_content = await self._generate_section_content(
                section, topic, common_keywords, words_per_section
            )
            content_parts.append(section_content)

        # Generate conclusion
        conclusion_prompt = f"""
        Write a compelling conclusion for an article about "{topic}".
        
        Requirements:
        - 100-150 words
        - Summarize key takeaways
        - Include a call to action
        - End on a forward-looking note
        - Include the main keyword naturally
        """

        try:
            conclusion = await self._call_openai(conclusion_prompt, max_tokens=200)
            content_parts.append(conclusion.strip())
        except Exception as e:
            logger.error(f"Error generating conclusion: {str(e)}")
            content_parts.append(
                f"In conclusion, mastering {topic} is essential for modern success. Start implementing these strategies today to see immediate improvements."
            )

        return "\n\n".join(content_parts)

    async def _generate_section_content(
        self,
        section: Dict[str, Any],
        topic: str,
        keywords: Dict[str, int],
        target_words: int,
    ) -> str:
        """Generate content for a specific section"""

        h2 = section.get("h2", "")
        h3s = section.get("h3s", [])
        content_points = section.get("content_points", [])

        section_html = f"\n## {h2}\n\n"

        if not config.openai.api_key:
            # Generate mock content
            section_html += f"This section covers {h2.lower()}. "
            for h3 in h3s:
                section_html += f"\n### {h3}\n\n"
                section_html += f"Content about {h3.lower()} goes here. This would include detailed information, examples, and practical insights.\n\n"
            return section_html

        prompt = f"""
        Write detailed content for this section of an article about "{topic}":
        
        Section Title: {h2}
        Subsections: {", ".join(h3s)}
        Key Points to Cover: {", ".join(content_points)}
        
        Requirements:
        - {target_words} words approximately
        - Use H3 headings for subsections: {", ".join(h3s)}
        - Include specific examples and actionable advice
        - Natural keyword integration from: {", ".join(list(keywords.keys())[:5])}
        - Professional, informative tone
        - Use bullet points and lists where appropriate
        
        Format with markdown headers (### for H3).
        """

        try:
            section_content = await self._call_openai(
                prompt, max_tokens=target_words * 2
            )
            section_html += section_content.strip()
        except Exception as e:
            logger.error(f"Error generating section content: {str(e)}")
            # Fallback content
            for h3 in h3s:
                section_html += f"\n### {h3}\n\n"
                section_html += f"This subsection provides comprehensive information about {h3.lower()}. It includes practical examples, best practices, and actionable insights that you can implement immediately.\n\n"

        return section_html

    def _generate_mock_content(
        self, topic: str, outline: Dict[str, Any], target_word_count: int
    ) -> str:
        """Generate mock content when OpenAI API is not available"""

        content_parts = []

        # Introduction
        intro = f"""In today's rapidly evolving digital landscape, {topic} has become more important than ever. Whether you're a seasoned professional or just getting started, understanding the nuances of {topic} can make the difference between success and mediocrity.

This comprehensive guide will walk you through everything you need to know about {topic}, from the basics to advanced strategies. We'll explore the latest trends, best practices, and provide you with actionable insights that you can implement immediately."""

        content_parts.append(intro)

        # Generate content for each section
        sections = outline.get("sections", [])
        for section in sections:
            h2 = section.get("h2", "")
            h3s = section.get("h3s", [])

            section_content = f"\n## {h2}\n\n"
            section_content += f"This section provides detailed coverage of {h2.lower()}. Understanding this aspect of {topic} is crucial for achieving optimal results.\n\n"

            for h3 in h3s:
                section_content += f"### {h3}\n\n"
                section_content += f"When it comes to {h3.lower()}, there are several key factors to consider. Industry experts recommend focusing on quality, consistency, and measurable outcomes. Here are the essential elements you need to know:\n\n"
                section_content += f"- **Key Principle 1**: Focus on user experience and value delivery\n"
                section_content += f"- **Key Principle 2**: Maintain consistency across all touchpoints\n"
                section_content += (
                    f"- **Key Principle 3**: Measure and optimize based on data\n\n"
                )
                section_content += f"By implementing these strategies for {h3.lower()}, you'll be well-positioned to achieve your goals and stay ahead of the competition.\n\n"

            content_parts.append(section_content)

        # Conclusion
        conclusion = f"""## Conclusion

Mastering {topic} requires dedication, continuous learning, and practical application of the strategies outlined in this guide. The landscape is constantly evolving, but the fundamental principles remain consistent: focus on quality, understand your audience, and always strive for improvement.

As you implement these strategies, remember that success doesn't happen overnight. Start with the basics, build a solid foundation, and gradually incorporate more advanced techniques. With persistence and the right approach, you'll see significant improvements in your results.

Ready to take your {topic} to the next level? Start implementing these strategies today and watch your success grow."""

        content_parts.append(conclusion)

        return "\n\n".join(content_parts)

    async def _call_openai(self, prompt: str, max_tokens: int = None) -> str:
        """Make API call to OpenAI"""
        try:
            response = await openai.ChatCompletion.acreate(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": "You are an expert SEO content writer who creates high-quality, engaging articles that rank well in search engines.",
                    },
                    {"role": "user", "content": prompt},
                ],
                max_tokens=max_tokens or self.max_tokens,
                temperature=self.temperature,
            )
            return response.choices[0].message.content
        except Exception as e:
            logger.error(f"OpenAI API error: {str(e)}")
            raise

    def _analyze_keywords(
        self, content: str, topic: str, serp_analysis: Dict[str, Any]
    ) -> KeywordAnalysis:
        """Analyze keyword usage in the generated content"""

        content_lower = content.lower()
        words = re.findall(r"\b[a-zA-Z]{3,}\b", content_lower)
        word_freq = Counter(words)

        # Primary keywords (should include the main topic)
        primary_keywords = [topic.lower()]

        # Secondary keywords from SERP analysis
        serp_keywords = serp_analysis.get("common_keywords", {})
        secondary_keywords = list(serp_keywords.keys())[:10]

        # Calculate keyword density
        total_words = len(words)
        keyword_density = {}

        for keyword in primary_keywords + secondary_keywords:
            count = content_lower.count(keyword.lower())
            density = (count / total_words) * 100 if total_words > 0 else 0
            keyword_density[keyword] = round(density, 2)

        return KeywordAnalysis(
            primary_keywords=primary_keywords,
            secondary_keywords=secondary_keywords,
            keyword_density=keyword_density,
        )

    def _generate_internal_links(
        self, content: str, topic: str
    ) -> List[InternalLinkSuggestion]:
        """Generate internal linking suggestions"""

        suggestions = [
            InternalLinkSuggestion(
                anchor_text="SEO best practices",
                target_page="/seo-guide",
                context="Link to comprehensive SEO guide when discussing optimization",
            ),
            InternalLinkSuggestion(
                anchor_text="content marketing strategy",
                target_page="/content-marketing",
                context="Link to content marketing resources",
            ),
            InternalLinkSuggestion(
                anchor_text="keyword research tools",
                target_page="/keyword-tools",
                context="Link to keyword research tool comparisons",
            ),
            InternalLinkSuggestion(
                anchor_text="analytics and tracking",
                target_page="/analytics-guide",
                context="Link to analytics setup guide",
            ),
            InternalLinkSuggestion(
                anchor_text=f"{topic} checklist",
                target_page=f"/{topic.lower().replace(' ', '-')}-checklist",
                context=f"Link to downloadable {topic} checklist",
            ),
        ]

        return suggestions[:3]  # Return top 3 suggestions

    def _generate_external_links(
        self, content: str, topic: str
    ) -> List[ExternalLinkSuggestion]:
        """Generate external linking suggestions"""

        suggestions = [
            ExternalLinkSuggestion(
                anchor_text="Google's SEO guidelines",
                target_url="https://developers.google.com/search/docs",
                domain="developers.google.com",
                context="Reference official Google documentation for SEO best practices",
                credibility_reason="Official Google documentation provides authoritative SEO guidance",
            ),
            ExternalLinkSuggestion(
                anchor_text="industry research report",
                target_url="https://www.hubspot.com/marketing-statistics",
                domain="hubspot.com",
                context="Cite recent industry statistics and trends",
                credibility_reason="HubSpot is a recognized authority in marketing research",
            ),
            ExternalLinkSuggestion(
                anchor_text="case study analysis",
                target_url="https://moz.com/blog",
                domain="moz.com",
                context="Reference detailed case studies and expert analysis",
                credibility_reason="Moz is a trusted SEO industry publication",
            ),
            ExternalLinkSuggestion(
                anchor_text="academic research",
                target_url="https://scholar.google.com",
                domain="scholar.google.com",
                context="Link to peer-reviewed research supporting key claims",
                credibility_reason="Google Scholar provides access to academic research",
            ),
        ]

        return suggestions[:3]  # Return top 3 suggestions

    def _calculate_quality_metrics(
        self, content: str, title: str, keywords_analysis: KeywordAnalysis
    ) -> QualityMetrics:
        """Calculate quality metrics for the generated content"""

        # Word count
        word_count = len(content.split())

        # Readability score using textstat
        try:
            readability_score = textstat.flesch_reading_ease(content)
            # Convert to 0-100 scale where higher is better
            readability_score = max(0, min(100, readability_score))
        except:
            readability_score = 70.0  # Default reasonable score

        # SEO score based on various factors
        seo_factors = {
            "title_length": 50 <= len(title) <= 60,
            "word_count": 1000 <= word_count <= 3000,
            "keyword_in_title": any(
                kw in title.lower() for kw in keywords_analysis.primary_keywords
            ),
            "header_structure": "##" in content and "###" in content,
            "keyword_density": any(
                1 <= density <= 3
                for density in keywords_analysis.keyword_density.values()
            ),
        }

        seo_score = (sum(seo_factors.values()) / len(seo_factors)) * 100

        # Overall quality score (combination of factors)
        quality_score = (
            seo_score * 0.4 + readability_score * 0.3 + min(100, word_count / 15) * 0.3
        )

        return QualityMetrics(
            quality_score=round(quality_score, 1),
            seo_score=round(seo_score, 1),
            readability_score=round(readability_score, 1),
            word_count=word_count,
            keyword_optimization=seo_factors["keyword_density"],
            header_structure_valid=seo_factors["header_structure"],
        )
