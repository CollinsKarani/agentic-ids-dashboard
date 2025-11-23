#utils/llm_client.py
import os
import streamlit as st
from openai import OpenAI

class LLMClient:
    def __init__(self):
        self.client = None
        self.model = "gpt-3.5-turbo"  # Cheaper than GPT-4
        self.setup_client()
    
    def setup_client(self):
        """Setup OpenAI client if API key is available"""
        openai_key = st.secrets.get("OPENAI_API_KEY") or os.getenv("OPENAI_API_KEY")
        
        if openai_key:
            try:
                self.client = OpenAI(api_key=openai_key)
                st.success("✅ Connected to OpenAI")
                return True
            except Exception as e:
                st.error(f"❌ OpenAI setup failed: {e}")
                return False
        else:
            st.warning("⚠️ No OpenAI API key found. Using enhanced static responses.")
            return False
    
    def generate_response(self, prompt, context_data):
        """Generate response using OpenAI or fallback"""
        if self.client:
            return self._call_openai(prompt, context_data)
        else:
            return self._fallback_response(prompt, context_data)
    
    def _call_openai(self, prompt, context_data):
        """Call OpenAI API for real Gen AI responses"""
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": self._build_system_prompt(context_data)},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.7,
                max_tokens=800
            )
            return response.choices[0].message.content
        except Exception as e:
            return f"❌ AI service error: {str(e)}\n\nPlease check your API key or try again later."
    
    def _fallback_response(self, prompt, context_data):
        """Enhanced fallback responses when no API key"""
        section_type = context_data.get("section_type", "unknown")
        
        if "explain" in prompt.lower() or "what" in prompt.lower():
            return self._get_static_explanation(section_type, context_data)
        elif "compare" in prompt.lower() or "best" in prompt.lower():
            return self._get_static_comparison(section_type, context_data)
        else:
            return self._get_general_response(section_type, context_data)
    
    def _get_static_explanation(self, section_type, context_data):
        """Enhanced static explanations"""
        explanations = {
            "model_metrics": """
**Model Performance Analysis:**

This table shows how different machine learning models perform at detecting network attacks. 

**Key Metrics:**
- **Accuracy**: Overall correctness across all attack types
- **Precision**: How many detected attacks were real attacks (quality)
- **Recall**: How many real attacks were detected (coverage)  
- **F1 Score**: Balanced measure of precision and recall

**What to look for:**
- Models with high accuracy AND high F1 score
- Consistent performance across different attack types
- GPU models often provide best speed/accuracy balance

*Enable OpenAI API for detailed AI analysis of your specific model performance.*
""",
            "confusion_matrix": """
**Confusion Matrix Explanation:**

This matrix shows how well your system distinguishes between different attack types.

**How to read it:**
- Rows = Actual attack types that occurred
- Columns = What the model predicted
- Diagonal (green) = Correct classifications
- Off-diagonal = Misclassifications

**Security Insights:**
- Bright diagonal = Good detection for that attack type
- Bright off-diagonal = Common confusion patterns
- Dark cells = Rare or well-detected attacks

*Enable OpenAI API for specific confusion pattern analysis.*
""",
            "attack_distribution": """
**Attack Distribution Analysis:**

This chart shows which types of attacks are most common in your network.

**Security Implications:**
- High-frequency attacks = Current threat landscape
- Rare attacks = Potential emerging threats
- Balanced distribution = Diverse attack vectors

**Response Priorities:**
Focus security resources on the most common attack types first.

*Enable OpenAI API for detailed threat analysis and recommendations.*
"""
        }
        return explanations.get(section_type, "I can explain this visualization in detail. Enable OpenAI API for AI-powered analysis.")
    
    def _get_static_comparison(self, section_type, context_data):
        """Enhanced static comparisons"""
        if section_type == "model_metrics":
            model_data = context_data.get("model_data")
            if model_data is not None and not model_data.empty:
                if 'Log_Acc' in model_data.columns:
                    best_model = model_data.loc[model_data['Log_Acc'].idxmax()]
                    return f"Based on the data, **{best_model['Model']}** appears to have the best accuracy at {best_model['Log_Acc']:.1f}%. For detailed comparison of precision, recall, and trade-offs between models, enable OpenAI API access."
        
        return "I can compare different aspects of this data. Enable OpenAI API for comprehensive AI-powered comparisons and recommendations."
    
    def _get_general_response(self, section_type, context_data):
        """General enhanced responses"""
        return f"I can provide detailed analysis of this {section_type.replace('_', ' ')} visualization. To get AI-powered insights, pattern recognition, and security recommendations, please set up your OpenAI API key."
    
    def _build_system_prompt(self, context_data):
        """Build system prompt for OpenAI"""
        section_type = context_data.get("section_type", "unknown")
        
        return f"""You are an expert cybersecurity data analyst. Analyze this {section_type} visualization and provide:

1. **Key Insights**: What the data reveals about security threats
2. **Pattern Analysis**: Notable patterns, anomalies, or trends  
3. **Security Implications**: What this means for network security
4. **Actionable Recommendations**: Specific steps to improve detection

Be concise, analytical, and focus on practical cybersecurity insights. Use markdown for readability."""
