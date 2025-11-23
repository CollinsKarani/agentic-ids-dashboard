import os
import streamlit as st
from openai import OpenAI
import pandas as pd
import numpy as np
from config.constants import label_map, mitre_mapping


class IDSAssistant:
    def __init__(self):
        self.client = None
        self.model = "gpt-3.5-turbo"
        self.setup_client()
    
    def setup_client(self):
        """Setup OpenAI client"""
        openai_key = st.secrets.get("OPENAI_API_KEY") or os.getenv("OPENAI_API_KEY")
        
        if openai_key:
            try:
                self.client = OpenAI(api_key=openai_key)
                return True
            except Exception as e:
                st.error(f"❌ OpenAI setup failed: {e}")
                return False
        return False
    

    def generate_response(self, user_input, section_type, context_data, chat_history):
        """Generate AI response tailored to the specific visualization"""
        if not self.client:
            return "🔒 AI features require an OpenAI API key. Please configure your API key to enable AI analysis."
        
        try:
            visualization_context = self._build_visualization_context(section_type, context_data)
            
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": f"""
You are a cybersecurity data analyst. The user is asking about a specific visualization.

SECTION: {section_type.upper()}
CONTEXT:
{visualization_context}

INSTRUCTIONS:
- Answer ONLY about the content shown in this specific visualization.
- Provide direct, concise insights (2–3 short paragraphs).
- Interpret the data, patterns, anomalies, and what they mean.
- Use simple language. Avoid guessing unknown information.
"""
                    },
                    {"role": "user", "content": user_input}
                ],
                temperature=0.7,
                max_tokens=500,
            )
            return response.choices[0].message.content
            
        except Exception as e:
            return f"❌ Error generating response: {str(e)}"



    # =========================
    #   CONTEXT BUILDING
    # =========================
    
    def _build_visualization_context(self, section_type, context_data):
        """Build detailed context for AI based on page"""
        
        if section_type == "model_metrics":
            return self._build_model_metrics_context(context_data)

        elif section_type == "confusion_matrix":
            return self._build_confusion_matrix_context(context_data)

        elif section_type == "attack_distribution":
            return self._build_attack_distribution_context(context_data)

        elif section_type == "attack_map":
            return self._build_attack_map_context(context_data)

        elif section_type == "threat_intel":
            return self._build_threat_intel_context(context_data)

        # NEW — FIX FOR OVERVIEW PAGE
        elif section_type == "overview":
            return self._build_overview_context(context_data)

        return f"Analyzing {section_type} visualization"



    # =========================
    #   OVERVIEW CONTEXT  (NEW)
    # =========================
    def _build_overview_context(self, context_data):
        context = "FUSION IDS OVERVIEW:\n"

        # Metrics block
        metrics = context_data.get("metrics", {})
        if metrics:
            context += (
                f"- Fusion Accuracy: {metrics.get('accuracy'):.3f}\n"
                f"- Precision: {metrics.get('precision'):.3f}\n"
                f"- Recall: {metrics.get('recall'):.3f}\n"
                f"- F1 Score: {metrics.get('f1'):.3f}\n"
            )

        # Confusion matrix
        cm = context_data.get("cm_data")
        labels = context_data.get("labels", [])

        if cm is not None and len(labels) > 0:
            total = cm.sum()
            correct = np.trace(cm)
            acc = correct / total if total > 0 else 0

            context += (
                f"- Total predictions in confusion matrix: {total}\n"
                f"- Correct classifications: {correct}\n"
                f"- Matrix accuracy: {acc:.3f}\n"
                f"- Labels: {', '.join(labels)}\n"
            )

        # Attack distribution
        attack_data = context_data.get("attack_data")
        if attack_data is not None and not attack_data.empty:
            most = attack_data.loc[attack_data["Count"].idxmax()]
            context += (
                f"- Most frequent attack: {most['Attack']} "
                f"({most['Count']} samples)\n"
            )

        return context



    # =========================
    #   OTHER CONTEXT BUILDERS
    # =========================

    def _build_model_metrics_context(self, context_data):
        model_data = context_data.get("model_data")
        if model_data is None or model_data.empty:
            return "Model performance comparison table - data unavailable"
        
        context = "MODEL PERFORMANCE COMPARISON:\n"
        
        if 'Log_Acc' in model_data.columns:
            best = model_data.loc[model_data['Log_Acc'].idxmax()]
            worst = model_data.loc[model_data['Log_Acc'].idxmin()]
            
            context += f"- Best model: {best['Model']} ({best['Log_Acc']:.1f}%)\n"
            context += f"- Worst model: {worst['Model']} ({worst['Log_Acc']:.1f}%)\n"
            context += f"- Models evaluated: {len(model_data)}\n"
        
        return context


    def _build_confusion_matrix_context(self, context_data):
        cm = context_data.get("cm_data")
        labels = context_data.get("labels", [])
        
        if cm is None or len(labels) == 0:
            return "Confusion matrix - data unavailable"
        
        total = np.sum(cm)
        correct = np.trace(cm)
        acc = correct / total if total else 0
        
        return (
            f"CONFUSION MATRIX:\n"
            f"- Total predictions: {total}\n"
            f"- Correct: {correct}\n"
            f"- Accuracy: {acc:.3f}\n"
            f"- Classes: {', '.join(labels)}\n"
        )


    def _build_attack_distribution_context(self, context_data):
        attack_data = context_data.get("attack_data")
        
        if attack_data is None or attack_data.empty:
            return "Attack distribution chart - data unavailable"
        
        total = attack_data["Count"].sum()
        most = attack_data.loc[attack_data["Count"].idxmax()]
        
        return (
            f"ATTACK DISTRIBUTION:\n"
            f"- Total attacks: {total}\n"
            f"- Most common: {most['Attack']} ({most['Count']})\n"
            f"- Attack types: {len(attack_data)}\n"
        )


    def _build_attack_map_context(self, context_data):
        map_data = context_data.get("map_data")
        
        if map_data is None or map_data.empty:
            return "Attack map - no geolocation data available"
        
        return (
            f"ATTACK MAP:\n"
            f"- Points plotted: {len(map_data)}\n"
            f"- Unique locations: {len(map_data.dropna(subset=['Lat', 'Long']))}\n"
        )


    def _build_threat_intel_context(self, context_data):
        tab_name = context_data.get("tab_name", "general")
        return f"THREAT INTELLIGENCE — {tab_name.upper()}"
