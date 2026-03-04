import openai
from typing import Optional
from loguru import logger
from ..config import get_settings


class AISummarizer:
    """AI-powered news summarization for Thai language"""
    
    def __init__(self):
        settings = get_settings()
        self.api_key = settings.OPENAI_API_KEY
        self.enabled = bool(self.api_key)
        
        if self.enabled:
            openai.api_key = self.api_key
    
    def summarize(self, title: str, content: str, max_length: int = 200) -> Optional[str]:
        """Summarize Thai news article"""
        if not self.enabled:
            # Return simple extractive summary
            return self._simple_summarize(content, max_length)
        
        try:
            prompt = f"""สรุปข่าวต่อไปนี้ให้กระชับ ไม่เกิน {max_length} ตัวอักษร:

หัวข้อ: {title}
เนื้อหา: {content[:2000]}

สรุป:"""
            
            response = openai.ChatCompletion.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": "คุณคือผู้ช่วยสรุปข่าวภาษาไทย"},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=150,
                temperature=0.5
            )
            
            summary = response.choices[0].message.content.strip()
            return summary
            
        except Exception as e:
            logger.error(f"AI summarization failed: {e}")
            return self._simple_summarize(content, max_length)
    
    def _simple_summarize(self, content: str, max_length: int = 200) -> str:
        """Simple extractive summary when AI is not available"""
        # Remove HTML tags
        import re
        text = re.sub(r'<[^>]+>', '', content)
        text = text.strip()
        
        # Get first sentences
        sentences = text.split('。')
        summary = ""
        
        for sentence in sentences:
            if len(summary) + len(sentence) <= max_length:
                summary += sentence + " "
            else:
                break
        
        return summary.strip() or text[:max_length]
    
    def analyze_sentiment(self, text: str) -> str:
        """Analyze sentiment of Thai text"""
        if not self.enabled:
            return self._simple_sentiment(text)
        
        try:
            prompt = f"""วิเคราะห์อารมณ์ของข้อความต่อไปนี้ (positive/negative/neutral):

{text[:500]}

ผลลัพธ์:"""
            
            response = openai.ChatCompletion.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": "คุณคือผู้ช่วยวิเคราะห์อารมณ์ข้อความภาษาไทย"},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=10,
                temperature=0.3
            )
            
            sentiment = response.choices[0].message.content.strip().lower()
            
            if "positive" in sentiment or "บวก" in sentiment or "ดี" in sentiment:
                return "positive"
            elif "negative" in sentiment or "ลบ" in sentiment or "แย่" in sentiment:
                return "negative"
            return "neutral"
            
        except Exception as e:
            logger.error(f"Sentiment analysis failed: {e}")
            return self._simple_sentiment(text)
    
    def _simple_sentiment(self, text: str) -> str:
        """Simple keyword-based sentiment"""
        positive_words = ["ดี", "ช่วยเหลือ", "รอด", "สำเร็จ", "พัฒนา", "ชนะ", "รักษา"]
        negative_words = ["ตาย", "เสียชีวิต", "บาดเจ็บ", "สาหัส", "หาย", "โจร", "อันตราย", "วิกฤติ"]
        
        text = text.lower()
        pos_count = sum(1 for w in positive_words if w in text)
        neg_count = sum(1 for w in negative_words if w in text)
        
        if pos_count > neg_count:
            return "positive"
        elif neg_count > pos_count:
            return "negative"
        return "neutral"
    
    def categorize_news(self, title: str, content: str) -> tuple:
        """Categorize news using AI"""
        if not self.enabled:
            return None, None
        
        try:
            prompt = f"""จัดหมวดหมู่ข่าวต่อไปนี้ (disaster/health/security/economy/social/general) และระดับความสำคัญ (critical/high/medium/low):

หัวข้อ: {title}
เนื้อหา: {content[:1000]}

ตอบในรูปแบบ: category|severity"""
            
            response = openai.ChatCompletion.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": "คุณคือผู้ช่วยจัดหมวดหมู่ข่าว"},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=20,
                temperature=0.3
            )
            
            result = response.choices[0].message.content.strip().split("|")
            category = result[0].strip() if len(result) > 0 else "general"
            severity = result[1].strip() if len(result) > 1 else "low"
            
            return category, severity
            
        except Exception as e:
            logger.error(f"Categorization failed: {e}")
            return None, None
