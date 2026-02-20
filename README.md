# Pydantic AI & Gradio Chatbot

Pydantic AI framework ve Gradio kullanarak geliştirilmiş, streaming destekli, tip güvenli bir chatbot uygulaması.

## 🚀 Özellikler

- **Pydantic AI Framework**: Agentic workflow yönetimi için Pydantic AI kullanımı
- **Gradio UI**: Modern ve kullanıcı dostu chat arayüzü
- **Streaming Yanıtlar**: Real-time yanıt akışı desteği
- **Tip Güvenliği**: Pydantic modelleri ile tam tip kontrolü
- **Dependency Injection**: Pydantic AI'nın bağımlılık enjeksiyon sistemi
- **Hata Yönetimi**: Kapsamlı hata yakalama ve kullanıcı dostu mesajlar
- **Async/Await**: Asenkron programlama ile yüksek performans

## 📋 Gereksinimler

- Python 3.12 veya üzeri (3.11+ da çalışır ama 3.12+ önerilir)
- OpenAI API anahtarı

## 🔧 Kurulum

### 1. Projeyi Klonlayın veya İndirin

```bash
cd chatbott
```

### 2. Sanal Ortam Oluşturun (Önerilir)

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Linux/Mac
python3 -m venv venv
source venv/bin/activate
```

### 3. Bağımlılıkları Yükleyin

```bash
pip install -r requirements.txt
```

### 4. Ortam Değişkenlerini Yapılandırın

`.env.example` dosyasını kopyalayıp `.env` olarak kaydedin:

```bash
# Windows
copy .env.example .env

# Linux/Mac
cp .env.example .env
```

`.env` dosyasını açın ve OpenAI API anahtarınızı ekleyin:

```env
OPENAI_API_KEY=sk-your-actual-api-key-here
```

## 🎯 Kullanım

### Uygulamayı Başlatma

```bash
python app.py
```

Uygulama başladıktan sonra tarayıcınızda şu adrese gidin:

```
http://localhost:7860
```

### Chat Arayüzü

- Chat arayüzünde mesajınızı yazın ve Enter'a basın veya gönder butonuna tıklayın
- Bot yanıtı streaming (akış) şeklinde gerçek zamanlı olarak görünecektir
- Örnek sorular için sağ taraftaki örnekleri kullanabilirsiniz

## 📁 Proje Yapısı

```
chatbott/
├── app.py                 # Ana uygulama dosyası
├── requirements.txt       # Python bağımlılıkları
├── .env.example          # Ortam değişkenleri şablonu
├── .env                  # Gerçek API anahtarları (gitignore'da olmalı)
└── README.md             # Bu dosya
```

## 🏗️ Mimari

### Dependency Injection

Uygulama, Pydantic AI'nın dependency injection sistemini kullanır:

```python
@dataclass
class Deps:
    client: httpx.AsyncClient

agent = Agent(
    'openai:gpt-4o-mini',
    deps_type=Deps,
)
```

### Streaming Yanıtlar

Yanıtlar `agent.run_stream()` ve `result.stream_text()` kullanılarak streaming şeklinde alınır:

```python
async with agent.run_stream(message, deps=deps) as result:
    async for text_chunk in result.stream_text():
        yield text_chunk
```

### Mesaj Formatı Dönüşümü

Gradio'nun mesaj formatı (`[[user_msg, bot_msg], ...]`) OpenAI formatına (`[{"role": "user", "content": "..."}, ...]`) dönüştürülür.

## 🔒 Güvenlik Notları

- `.env` dosyasını asla git'e eklemeyin
- API anahtarınızı güvende tutun
- Production ortamında `server_name` ve `share` parametrelerini güvenlik gereksinimlerinize göre ayarlayın

## 🐛 Sorun Giderme

### "OPENAI_API_KEY bulunamadı" Hatası

- `.env` dosyasının proje kök dizininde olduğundan emin olun
- `.env` dosyasında `OPENAI_API_KEY` değişkeninin doğru yazıldığından emin olun
- API anahtarının geçerli olduğundan emin olun

### Port Zaten Kullanımda

Eğer 7860 portu kullanımda ise, `app.py` dosyasındaki `server_port` parametresini değiştirebilirsiniz:

```python
chat_interface.launch(server_port=7861)
```

### Bağımlılık Hataları

Tüm bağımlılıkların doğru yüklendiğinden emin olun:

```bash
pip install --upgrade -r requirements.txt
```

## 📚 Kaynaklar

- [Pydantic AI Dokümantasyonu](https://ai.pydantic.dev/)
- [Gradio Dokümantasyonu](https://www.gradio.app/docs/)
- [OpenAI API Dokümantasyonu](https://platform.openai.com/docs/)

## 📝 Lisans

Bu proje eğitim amaçlıdır. Kendi kullanımınız için özgürce kullanabilirsiniz.

## 🤝 Katkıda Bulunma

Katkılarınızı bekliyoruz! Lütfen pull request göndermeden önce kodunuzun PEP 8 standartlarına uygun olduğundan emin olun.

## 📧 İletişim

Sorularınız için issue açabilirsiniz.

---

**Not**: Bu uygulama Python 3.12+ ile test edilmiştir. Daha eski versiyonlarda bazı özellikler çalışmayabilir.
