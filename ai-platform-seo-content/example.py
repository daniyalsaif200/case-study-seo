#!/usr/bin/env python3
"""
Example script demonstrating the SEO Content Generation Service

This script shows how to:
1. Create a content generation job
2. Monitor job status
3. Retrieve generated content
4. Validate content quality

Run this after starting the service with docker-compose.
"""

import asyncio
import httpx
import json
import time
from typing import Dict, Any

BASE_URL = "http://localhost:8113"


async def create_content_job(topic: str, word_count: int = 1500) -> Dict[str, Any]:
    """Create a new content generation job"""
    async with httpx.AsyncClient() as client:
        response = await client.post(
            f"{BASE_URL}/content/generate",
            json={"topic": topic, "target_word_count": word_count, "language": "en"},
        )
        response.raise_for_status()
        return response.json()


async def get_job_status(job_id: int) -> Dict[str, Any]:
    """Get the current status of a job"""
    async with httpx.AsyncClient() as client:
        response = await client.get(f"{BASE_URL}/content/jobs/{job_id}")
        response.raise_for_status()
        return response.json()


async def wait_for_completion(job_id: int, max_wait: int = 300) -> Dict[str, Any]:
    """Wait for a job to complete"""
    start_time = time.time()

    while time.time() - start_time < max_wait:
        job = await get_job_status(job_id)
        status = job.get("status")

        print(f"Job {job_id} status: {status}")

        if status == "completed":
            return job
        elif status == "failed":
            print(f"Job failed: {job.get('error_message', 'Unknown error')}")
            return job

        await asyncio.sleep(5)  # Wait 5 seconds before checking again

    raise TimeoutError(f"Job {job_id} did not complete within {max_wait} seconds")


async def get_content_analytics(job_id: int) -> Dict[str, Any]:
    """Get detailed analytics for generated content"""
    async with httpx.AsyncClient() as client:
        response = await client.get(f"{BASE_URL}/content/jobs/{job_id}/analytics")
        response.raise_for_status()
        return response.json()


async def validate_content(job_id: int) -> Dict[str, Any]:
    """Validate content against SEO criteria"""
    async with httpx.AsyncClient() as client:
        response = await client.get(f"{BASE_URL}/content/jobs/{job_id}/validate")
        response.raise_for_status()
        return response.json()


async def get_service_stats() -> Dict[str, Any]:
    """Get overall service statistics"""
    async with httpx.AsyncClient() as client:
        response = await client.get(f"{BASE_URL}/content/stats")
        response.raise_for_status()
        return response.json()


async def main():
    """Main example workflow"""
    print("🚀 SEO Content Generation Service Example")
    print("=" * 50)

    # Example topic
    topic = "best productivity tools for remote teams"

    try:
        # 1. Create content generation job
        print(f"\n📝 Creating content generation job for: '{topic}'")
        job = await create_content_job(topic, word_count=1500)
        job_id = job["id"]
        print(f"✅ Job created with ID: {job_id}")

        # 2. Wait for completion
        print(f"\n⏳ Waiting for job {job_id} to complete...")
        completed_job = await wait_for_completion(job_id)

        if completed_job["status"] == "completed":
            print("✅ Content generation completed!")

            # 3. Display results
            print(f"\n📊 Generated Content Summary:")
            print(f"Title: {completed_job.get('title', 'N/A')}")
            print(f"Meta Description: {completed_job.get('meta_description', 'N/A')}")

            if completed_job.get("quality_metrics"):
                metrics = completed_job["quality_metrics"]
                print(f"Quality Score: {metrics.get('quality_score', 'N/A')}/100")
                print(f"SEO Score: {metrics.get('seo_score', 'N/A')}/100")
                print(
                    f"Readability Score: {metrics.get('readability_score', 'N/A')}/100"
                )
                print(f"Word Count: {metrics.get('word_count', 'N/A')}")

            # 4. Get detailed analytics
            print(f"\n📈 Getting detailed analytics...")
            analytics = await get_content_analytics(job_id)
            print(f"Generation Time: {analytics.get('generation_time', 'N/A')}")
            print(
                f"Content Stats: {json.dumps(analytics.get('content_stats', {}), indent=2)}"
            )

            # 5. Validate content
            print(f"\n✅ Validating content quality...")
            validation = await validate_content(job_id)
            print(f"Content Valid: {validation.get('is_valid', False)}")

            if validation.get("issues"):
                print("Issues found:")
                for issue in validation["issues"]:
                    print(f"  - {issue}")

            if validation.get("suggestions"):
                print("Suggestions:")
                for suggestion in validation["suggestions"]:
                    print(f"  - {suggestion}")

            # 6. Display content preview
            if completed_job.get("content"):
                content = completed_job["content"]
                preview = content[:500] + "..." if len(content) > 500 else content
                print(f"\n📄 Content Preview:")
                print("-" * 50)
                print(preview)
                print("-" * 50)

        else:
            print(
                f"❌ Job failed: {completed_job.get('error_message', 'Unknown error')}"
            )

        # 7. Get service statistics
        print(f"\n📊 Service Statistics:")
        stats = await get_service_stats()
        print(f"Total Jobs: {stats.get('total_jobs', 0)}")
        print(f"Success Rate: {stats.get('success_rate', 0):.1f}%")
        print(f"Average Quality Score: {stats.get('average_quality_score', 0):.1f}")
        print(f"Service Health: {stats.get('service_health', 'unknown')}")

    except httpx.HTTPError as e:
        print(f"❌ HTTP Error: {e}")
        print("Make sure the service is running on http://localhost:8113")
    except Exception as e:
        print(f"❌ Error: {e}")

    print(f"\n🎉 Example completed!")


if __name__ == "__main__":
    asyncio.run(main())
