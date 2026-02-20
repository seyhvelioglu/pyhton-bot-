"""
Pydantic AI & Gradio Chatbot Uygulaması

Bu uygulama, Pydantic AI framework'ü kullanarak yönetilen bir chatbot'tur.
Frontend olarak Gradio kullanılmaktadır ve streaming yanıt desteği sunar.
"""

import os
import logging
from dataclasses import dataclass
from typing import Any
from dotenv import load_dotenv
import httpx
import gradio as gr
from pydantic_ai import Agent
from pydantic_ai.exceptions import UnexpectedModelBehavior

# Ortam değişkenlerini yükle
load_dotenv()

# Logging yapılandırması
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


@dataclass
class Deps:
    """
    Dependency Injection için kullanılan dataclass.
    
    Runtime'da agent'a geçirilecek bağımlılıkları içerir.
    Bu yapı sayesinde HTTP client gibi kaynakları agent'a tip güvenli şekilde sağlayabiliriz.
    """
    client: httpx.AsyncClient


# Agent tanımı
# OpenAI GPT-4o-mini modelini kullanıyoruz
agent = Agent(
    'openai:gpt-4o-mini',
    system_prompt=(
        "Sen profesyonel, yardımcı ve bilgili bir asistansın. "
        "Kullanıcılara nazik ve anlaşılır bir dille yardımcı olursun. "
        "Soruları detaylı ve doğru bir şekilde yanıtlarsın. "
        "Eğer bir konuda emin değilsen, bunu açıkça belirtirsin."
    ),
    deps_type=Deps,
)

# Global deps instance - main fonksiyonunda oluşturulacak
deps: Deps | None = None


def convert_history_to_messages(history: list[list[str]]) -> list[dict[str, str]]:
    """
    Gradio chat geçmişini OpenAI mesaj formatına dönüştürür.
    
    Args:
        history: Gradio formatında mesaj geçmişi [[user_msg, bot_msg], ...]
    
    Returns:
        OpenAI formatında mesaj listesi [{"role": "user", "content": "..."}, ...]
    """
    messages = []
    for user_msg, bot_msg in history:
        if user_msg:
            messages.append({"role": "user", "content": user_msg})
        if bot_msg:
            messages.append({"role": "assistant", "content": bot_msg})
    return messages


async def chat(message: str, history: list[list[str]]) -> Any:
    """
    Gradio ChatInterface için chat fonksiyonu.
    
    Kullanıcı mesajını alır, agent'a gönderir ve streaming yanıtı döner.
    
    Args:
        message: Kullanıcının gönderdiği mesaj
        history: Gradio formatında sohbet geçmişi
    
    Yields:
        Streaming yanıt chunk'ları
    """
    global deps
    
    if deps is None:
        yield "Hata: Bağımlılıklar henüz yüklenmedi. Lütfen uygulamayı yeniden başlatın."
        return
    
    if not message or not message.strip():
        return
    
    try:
        # Mesaj geçmişini OpenAI formatına dönüştür
        message_history = convert_history_to_messages(history)
        
        logger.info(f"Kullanıcı mesajı alındı: {message[:50]}...")
        
        # Streaming yanıt al
        async with agent.run_stream(
            message,
            deps=deps,
            message_history=message_history
        ) as result:
            # Streaming text'i al ve yield et
            accumulated_text = ""
            async for text_chunk in result.stream_text():
                accumulated_text += text_chunk
                yield accumulated_text
            
            logger.info(f"Yanıt tamamlandı: {len(accumulated_text)} karakter")
    
    except UnexpectedModelBehavior as e:
        error_msg = f"Model davranış hatası: {str(e)}"
        logger.error(error_msg, exc_info=True)
        yield f"Üzgünüm, bir hata oluştu. Lütfen tekrar deneyin.\n\nHata: {error_msg}"
    
    except Exception as e:
        error_msg = f"Beklenmeyen hata: {str(e)}"
        logger.error(error_msg, exc_info=True)
        yield f"Üzgünüm, bir hata oluştu. Lütfen tekrar deneyin.\n\nHata: {error_msg}"


async def main():
    """
    Ana fonksiyon - Uygulamayı başlatır.
    
    HTTP client'ı oluşturur, dependency injection'ı yapılandırır
    ve Gradio arayüzünü başlatır.
    """
    global deps
    
    # OpenAI API anahtarını kontrol et
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise ValueError(
            "OPENAI_API_KEY ortam değişkeni bulunamadı. "
            "Lütfen .env dosyasını oluşturup API anahtarınızı ekleyin."
        )
    
    logger.info("Uygulama başlatılıyor...")
    
    # HTTP client ve dependency injection yapılandırması
    async with httpx.AsyncClient() as client:
        deps = Deps(client=client)
        
        logger.info("Dependency injection yapılandırıldı")
        
        # Gradio ChatInterface oluştur
        chat_interface = gr.ChatInterface(
            fn=chat,
            title="🤖 Pydantic AI Chatbot",
            description=(
                "Pydantic AI framework ile güçlendirilmiş akıllı chatbot. "
                "Sorularınızı sorun, size yardımcı olayım!"
            ),
            examples=[
                "Merhaba! Nasılsın?",
                "Python'da async/await nasıl kullanılır?",
                "Pydantic AI nedir?",
            ],
            theme=gr.themes.Soft(),
        )
        
        logger.info("Gradio arayüzü hazır")
        
        # Uygulamayı başlat
        chat_interface.launch(
            server_name="0.0.0.0",  # Tüm ağ arayüzlerinde dinle
            server_port=7860,       # Varsayılan Gradio portu
            share=False,            # Public URL oluşturma (güvenlik için False)
        )


if __name__ == "__main__":
    import asyncio
    
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("Uygulama kullanıcı tarafından durduruldu")
    except Exception as e:
        logger.error(f"Uygulama başlatılırken hata oluştu: {e}", exc_info=True)
        raise
