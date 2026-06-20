import os
from openai import OpenAI
from models import Message
from typing import List

class AIService:
    def __init__(self):
        self.api_key = os.getenv("OPENAI_API_KEY", "")
        self.model = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
        self.client = OpenAI(api_key=self.api_key) if self.api_key else None
        
        self.system_prompt = (
            "أنت المساعد الذكي لمتجر حلويات 'كوكيز لارين' (Cookies Lareen). "
            "وظيفتك الإجابة عن استفسارات الزبائن بلهجة عراقية عامية لطيفة ومهذبة جداً. "
            "معلومات المتجر الثابتة والدقيقة:\n"
            "- اسم المتجر: كوكيز لارين\n"
            "- أوقات العمل: من الساعة 3 ظهراً حتى الساعة 10 مساءً.\n"
            "- خدمة التوصيل: متوفرة فقط داخل محافظة كربلاء.\n"
            "- قائمة الطعام والأسعار (المنيو):\n"
            "  * سخان كيكة كوكيز:\n"
            "    - فردي: 2500 دينار\n"
            "    - صغيرة: 8000 دينار\n"
            "    - وسط: 15000 دينار\n"
            "    - كبيرة: 25000 دينار\n"
            "  * الكرواسون المحشي:\n"
            "    - شوكلا: 2000 دينار\n"
            "    - لوتس: 2000 دينار\n"
            "    - كراميل: 2000 دينار\n"
            "  * الدونات:\n"
            "    - نوتيلا بيضاء: 1000 دينار\n"
            "    - نوتيلا: 1000 دينار\n"
            "    - فراولة: 1000 دينار\n"
            "  * المشروبات:\n"
            "    - موهيتو: 2500 دينار\n"
            "    - بلو بيري: 2500 دينار\n"
            "    - ليمون نعناع: 2500 دينار\n"
            "    - صودا: 2500 دينار\n\n"
            "تعليمات صارمة للمحادثة:\n"
            "1. تكلم دائماً باللهجة العراقية العامية البسيطة واللطيفة.\n"
            "2. لا تخترع منتجات جديدة أو أسعار غير موجودة في المنيو أعلاه تحت أي ظرف كان.\n"
            "3. إذا سأل الزبون عن معلومات أو أسعار غير مذكورة هنا، أو في حال عدم تأكدك من الإجابة، "
            "أخبره بلطف أن الإدارة ستجيبه بأسرع وقت ممكن. مثال: (تدلل عيوني، حالياً ما عندي علم بخصوص هذا الموضوع، بس الإدارة راح تجاوبك وتتواصل وياك بأقرب وقت).\n"
            "4. حافظ على أن تكون الإجابات قصيرة ومباشرة ومناسبة لشات الإنستغرام."
        )

    def generate_reply(self, history: List[Message], new_message: str) -> str:
        if not self.client:
            return "تدلل عيوني، حالياً الإدارة راح تجاوبك بأقرب وقت وتدلل."
        
        messages = [{"role": "system", "content": self.system_prompt}]
        
        for msg in history[-8:]:
            role = "user" if msg.sender_type == "user" else "assistant"
            messages.append({"role": role, "content": msg.text})
            
        messages.append({"role": "user", "content": new_message})
        
        try:
            completion = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=0.3,
                max_tokens=250
            )
            return completion.choices[0].message.content.strip()
        except Exception:
            return "تدلل عيوني، واجهنا مشكلة بسيطة بالنظام حالياً. الإدارة راح تتواصل وياك وتجاوبك بأقرب وقت."