import httpx
import json
from typing import List, Dict, Any, Optional
from bs4 import BeautifulSoup
import re
from collections import Counter

from ai_platform_seo_content.schemas.content import SerpResultSchema
from ai_platform_seo_content.config.settings import config
from api_common.api.logger import logger


class SerpAnalyzer:
    """Service for analyzing Search Engine Results Pages (SERP)"""

    def __init__(self):
        self.serp_api_key = config.serp_api.api_key
        self.base_url = config.serp_api.base_url

    async def get_serp_results(
        self, query: str, num_results: int = 10
    ) -> List[SerpResultSchema]:
        """
        Fetch SERP results for a given query
        If API key is not available, return mock data
        """
        if not self.serp_api_key:
            logger.warning("SERP API key not configured, using mock data")
            return self._get_mock_serp_results(query, num_results)

        try:
            params = {
                "engine": config.serp_api.engine,
                "q": query,
                "api_key": self.serp_api_key,
                "location": config.serp_api.location,
                "hl": config.serp_api.language,
                "num": num_results,
            }

            async with httpx.AsyncClient() as client:
                response = await client.get(self.base_url, params=params)
                response.raise_for_status()

                data = response.json()
                return self._parse_serp_response(data)

        except Exception as e:
            logger.error(f"Error fetching SERP results: {str(e)}")
            return self._get_mock_serp_results(query, num_results)

    def _parse_serp_response(self, data: Dict[str, Any]) -> List[SerpResultSchema]:
        """Parse SERP API response into structured data"""
        results = []
        organic_results = data.get("organic_results", [])

        for i, result in enumerate(organic_results[:10]):
            serp_result = SerpResultSchema(
                rank=i + 1,
                url=result.get("link", ""),
                title=result.get("title", ""),
                snippet=result.get("snippet", ""),
                domain=self._extract_domain(result.get("link", "")),
            )
            results.append(serp_result)

        return results

    def _get_mock_serp_results(
        self, query: str, num_results: int
    ) -> List[SerpResultSchema]:
        """Generate realistic mock SERP data for testing"""
        mock_results = [
            {
                "rank": 1,
                "url": "https://example.com/productivity-tools-remote-teams",
                "title": "15 Best Productivity Tools for Remote Teams in 2025",
                "snippet": "Discover the top productivity tools that help remote teams collaborate effectively. From project management to communication platforms...",
                "domain": "example.com",
            },
            {
                "rank": 2,
                "url": "https://techblog.com/remote-work-productivity",
                "title": "Ultimate Guide to Remote Team Productivity Tools",
                "snippet": "Complete guide covering essential tools for remote teams including Slack, Asana, Zoom, and more. Boost your team's efficiency...",
                "domain": "techblog.com",
            },
            {
                "rank": 3,
                "url": "https://businessinsider.com/productivity-software-2025",
                "title": "Top 20 Productivity Software Solutions for Distributed Teams",
                "snippet": "Expert analysis of the best productivity software for remote and hybrid teams. Compare features, pricing, and user reviews...",
                "domain": "businessinsider.com",
            },
            {
                "rank": 4,
                "url": "https://remotework.com/tools-guide",
                "title": "Remote Work Tools: Complete Productivity Stack",
                "snippet": "Build the perfect productivity stack for your remote team. Tools for communication, project management, time tracking, and collaboration...",
                "domain": "remotework.com",
            },
            {
                "rank": 5,
                "url": "https://forbes.com/remote-team-tools",
                "title": "How Top Companies Use Productivity Tools for Remote Teams",
                "snippet": "Case studies from successful remote companies. Learn which tools drive productivity and how to implement them effectively...",
                "domain": "forbes.com",
            },
        ]

        # Customize mock data based on query
        customized_results = []
        for i, result in enumerate(mock_results[:num_results]):
            result["title"] = result["title"].replace(
                "productivity tools", query.lower()
            )
            result["snippet"] = result["snippet"].replace(
                "productivity tools", query.lower()
            )
            customized_results.append(SerpResultSchema(**result))

        return customized_results

    def analyze_serp_themes(
        self, serp_results: List[SerpResultSchema]
    ) -> Dict[str, Any]:
        """Analyze common themes and topics from SERP results"""
        all_text = []
        titles = []
        snippets = []

        for result in serp_results:
            titles.append(result.title)
            if result.snippet:
                snippets.append(result.snippet)
            all_text.extend([result.title, result.snippet or ""])

        # Extract common keywords and phrases
        combined_text = " ".join(all_text).lower()

        # Remove common stop words and extract meaningful terms
        stop_words = {
            "the",
            "and",
            "or",
            "but",
            "in",
            "on",
            "at",
            "to",
            "for",
            "of",
            "with",
            "by",
            "a",
            "an",
            "is",
            "are",
            "was",
            "were",
            "be",
            "been",
            "have",
            "has",
            "had",
            "do",
            "does",
            "did",
            "will",
            "would",
            "could",
            "should",
            "may",
            "might",
            "must",
            "can",
            "this",
            "that",
            "these",
            "those",
        }

        # Extract words and phrases
        words = re.findall(r"\b[a-zA-Z]{3,}\b", combined_text)
        filtered_words = [word for word in words if word not in stop_words]

        # Count frequency
        word_freq = Counter(filtered_words)
        common_keywords = dict(word_freq.most_common(20))

        # Extract common themes from titles
        title_themes = self._extract_themes_from_titles(titles)

        # Identify content structure patterns
        structure_patterns = self._analyze_content_structure(titles, snippets)

        return {
            "common_keywords": common_keywords,
            "title_themes": title_themes,
            "structure_patterns": structure_patterns,
            "top_domains": [result.domain for result in serp_results[:5]],
            "average_title_length": sum(len(result.title) for result in serp_results)
            / len(serp_results),
            "snippet_insights": self._analyze_snippets(snippets),
        }

    def _extract_themes_from_titles(self, titles: List[str]) -> List[str]:
        """Extract common themes from SERP titles"""
        themes = []

        # Look for common patterns
        patterns = [
            r"\d+\s+best\s+(\w+)",
            r"ultimate\s+guide\s+to\s+(\w+)",
            r"top\s+\d+\s+(\w+)",
            r"how\s+to\s+(\w+)",
            r"(\w+)\s+tools?",
            r"(\w+)\s+software",
            r"(\w+)\s+solutions?",
        ]

        for title in titles:
            title_lower = title.lower()
            for pattern in patterns:
                matches = re.findall(pattern, title_lower)
                themes.extend(matches)

        # Return most common themes
        theme_counter = Counter(themes)
        return [theme for theme, count in theme_counter.most_common(10)]

    def _analyze_content_structure(
        self, titles: List[str], snippets: List[str]
    ) -> Dict[str, Any]:
        """Analyze common content structure patterns"""
        structures = {
            "list_based": 0,
            "guide_format": 0,
            "comparison": 0,
            "how_to": 0,
            "review": 0,
        }

        all_content = titles + snippets

        for content in all_content:
            content_lower = content.lower()

            if re.search(r"\d+\s+(best|top|essential)", content_lower):
                structures["list_based"] += 1
            if re.search(r"(guide|complete|ultimate)", content_lower):
                structures["guide_format"] += 1
            if re.search(r"(vs|versus|compare|comparison)", content_lower):
                structures["comparison"] += 1
            if re.search(r"how\s+to", content_lower):
                structures["how_to"] += 1
            if re.search(r"(review|rating|pros|cons)", content_lower):
                structures["review"] += 1

        return structures

    def _analyze_snippets(self, snippets: List[str]) -> Dict[str, Any]:
        """Analyze snippet patterns for content insights"""
        if not snippets:
            return {}

        avg_length = sum(len(snippet) for snippet in snippets) / len(snippets)

        # Look for common snippet patterns
        action_words = []
        for snippet in snippets:
            # Extract action words (verbs)
            words = re.findall(
                r"\b(discover|learn|find|get|boost|improve|increase|optimize|enhance|build|create|manage|track|collaborate|communicate)\b",
                snippet.lower(),
            )
            action_words.extend(words)

        return {
            "average_length": avg_length,
            "common_action_words": dict(Counter(action_words).most_common(10)),
            "total_snippets": len(snippets),
        }

    def _extract_domain(self, url: str) -> str:
        """Extract domain from URL"""
        try:
            from urllib.parse import urlparse

            parsed = urlparse(url)
            return parsed.netloc.replace("www.", "")
        except:
            return ""

    def generate_content_outline(
        self, theme_analysis: Dict[str, Any], target_topic: str
    ) -> Dict[str, Any]:
        """Generate content outline based on SERP analysis"""

        # Create H1 based on most successful patterns
        h1_patterns = [
            f"The Complete Guide to {target_topic}",
            f"15 Best {target_topic} in 2025",
            f"Ultimate {target_topic} Guide for Professionals",
            f"How to Choose the Right {target_topic}",
        ]

        # Select H1 based on structure patterns
        structure_patterns = theme_analysis.get("structure_patterns", {})
        if structure_patterns.get("list_based", 0) > structure_patterns.get(
            "guide_format", 0
        ):
            h1 = f"15 Best {target_topic} in 2025"
        else:
            h1 = f"The Complete Guide to {target_topic}"

        # Generate sections based on common themes
        sections = []
        common_themes = theme_analysis.get("title_themes", [])

        # Standard sections for productivity tools content
        standard_sections = [
            {
                "h2": f"What Are {target_topic}?",
                "h3s": [
                    "Definition and Overview",
                    "Key Benefits",
                    "Why They Matter in 2025",
                ],
                "content_points": [
                    "Define the topic",
                    "Explain importance",
                    "Current trends",
                ],
            },
            {
                "h2": f"Top 15 {target_topic}",
                "h3s": [
                    "Communication Tools",
                    "Project Management",
                    "Time Tracking",
                    "Collaboration Platforms",
                ],
                "content_points": [
                    "Detailed tool reviews",
                    "Features comparison",
                    "Pricing information",
                ],
            },
            {
                "h2": "How to Choose the Right Tools",
                "h3s": [
                    "Assessment Criteria",
                    "Team Size Considerations",
                    "Budget Planning",
                ],
                "content_points": [
                    "Selection framework",
                    "Decision factors",
                    "Implementation tips",
                ],
            },
            {
                "h2": "Implementation Best Practices",
                "h3s": ["Getting Started", "Team Training", "Measuring Success"],
                "content_points": [
                    "Step-by-step guide",
                    "Common pitfalls",
                    "Success metrics",
                ],
            },
            {
                "h2": "Future Trends and Recommendations",
                "h3s": [
                    "Emerging Technologies",
                    "Market Predictions",
                    "Final Recommendations",
                ],
                "content_points": [
                    "Industry insights",
                    "Future outlook",
                    "Action items",
                ],
            },
        ]

        return {
            "h1": h1,
            "sections": standard_sections,
            "estimated_word_count": len(standard_sections) * 300,  # Rough estimate
            "seo_focus": theme_analysis.get("common_keywords", {}),
        }
