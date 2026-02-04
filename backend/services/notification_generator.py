import ollama
from typing import Dict, List

class NotificationGenerator:
    def __init__(self, model_name: str = "llama3:8b"):
        """Initialize with Ollama model"""
        self.model_name = model_name
    
    def build_citizen_context(self, profile: Dict) -> str:
        """Build context from citizen profile"""
        context_parts = [
            f"Citizen Profile:",
            f"- Age Range: {profile.get('age_range', 'Not specified')}",
            f"- Location: {profile.get('location_zone', 'Not specified')}",
            f"- Occupation: {profile.get('occupation_category', 'Not specified')}"
        ]
        
        if profile.get('registered_services'):
            services = ', '.join(profile['registered_services'])
            context_parts.append(f"- Registered Services: {services}")
        
        return '\n'.join(context_parts)
    
    def generate_notification(self, 
                            citizen_profile: Dict,
                            relevant_services: List[Dict]) -> str:
        """Generate personalized notification using local LLM"""
        
        # 1. Extract Name safely (Default to 'Citizen' if missing)
        citizen_name = citizen_profile.get('name', 'Citizen')

        # Build context
        citizen_context = self.build_citizen_context(citizen_profile)
        
        # Build services context
        # FIX: Wrapped svc['content'] in str() to prevent KeyError on dictionary slicing
        services_context = "\n\n".join([
            f"Service: {svc['metadata']['title']}\n"
            f"Category: {svc['metadata']['category']}\n"
            f"Details: {str(svc['content'])[:300]}..."
            for svc in relevant_services[:3]  # Top 3 services
        ])
        
        # Create prompt
        # IMPROVEMENT: Added explicit name instruction and fixed sign-off
        prompt = f"""You are a helpful government notification assistant.
        
Citizen Name: {citizen_name}

{citizen_context}

Relevant Government Services:
{services_context}

Generate a notification that:
IMPORTANT: (do not use placeholders like [Agency Name])
1. Starts with "Dear {citizen_name},"
2. Is friendly and clear
3. Highlights the most relevant service for this citizen
4. Includes specific deadlines or actions needed
5. Is concise (max 150 words)
6. Has a clear call-to-action
7. Sign off as "City Services Dept" (do not use placeholders like [Agency Name])

Notification:"""

        # Generate with Ollama
        response = ollama.generate(
            model=self.model_name,
            prompt=prompt
        )
        
        return response['response']
    
    def determine_priority(self, services: List[Dict]) -> str:
        """Determine notification priority"""
        # Check for urgent deadlines in service content
        for service in services:
            # FIX: Wrapped in str() to handle if content is a dict/object
            content = str(service.get('content', '')).lower()
            if 'deadline' in content or 'urgent' in content or 'expires' in content:
                return 'high'
        return 'normal'