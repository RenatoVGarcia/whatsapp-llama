Aqui está um **README.md** profissional e completo para o seu projeto, pronto para você copiar e salvar no diretório principal.

---

# 🤖 Agente IA para WhatsApp com Ollama & Playwright

Este projeto é um bot automatizado de atendimento para **WhatsApp Web**, integrado com um modelo de linguagem local via **Ollama (Llama 3.2)**. O agente monitora mensagens não lidas, mantém o histórico contextual das conversas por contato e responde autonomamente.

---

## 📌 Funcionalidades

* 📱 **Automação via Browser:** Conexão direta ao WhatsApp Web utilizando Playwright.


* 🧠 **Inteligência Artificial Local:** Respostas geradas por modelos LLM rodando localmente no Ollama (ex: `llama3.2`).


* 💬 **Memória de Conversa:** Mantém histórico recente por usuário para garantir respostas coerentes ao contexto.


* 🔐 **Sessão Persistente:** Salva o login do WhatsApp Web para não precisar escanear o QR Code a cada execução.


* 🚫 **Anti-Self-Reply:** Prevenção para evitar que o bot leia e responda suas próprias mensagens.



---

## 📂 Estrutura do Projeto

```text
.
├── bot.py           # Script principal (automação do WhatsApp e loop de monitoramento)
├── config.py        # Configurações do modelo, seletores CSS/XPath e prompts do sistema
├── ia.py            # Módulo de integração direta com a API do Ollama
├── memoria.py       # Gerenciamento do histórico e memória contextual dos chats
├── requirements.txt # Lista de dependências Python
└── whatsapp_session/# Pasta onde são gravados os cookies/sessão do navegador

```

---

## 🛠️ Pré-requisitos

Antes de iniciar, certifique-se de ter instalado em sua máquina:

1. **Python 3.10+**
2. **[Ollama](https://ollama.com/)** instalado e rodando localmente.
3. Modelo do Ollama baixado. Exemplo:
```bash
ollama pull llama3

```



---

## 🚀 Instalação e Configuração

### 1. Clonar o Repositório

```bash
git clone https://github.com/seu-usuario/seu-repositorio.git
cd seu-repositorio

```

### 2. Criar e Ativar o Ambiente Virtual

```bash
# Linux/macOS
python3 -m venv venv
source venv/bin/activate

# Windows
python -m venv venv
venv\Scripts\activate

```

### 3. Instalar Dependências

```bash
pip install -r requirements.txt
playwright install chromium

```

> **Nota:** Caso não tenha o arquivo `requirements.txt`, você pode gerá-lo ou instalar manualmente:
> ```bash
> pip install playwright ollama
> playwright install chromium
> 
> ```
> 
> 

---

## ⚙️ Configuração (`config.py`)

No arquivo `config.py`, você pode definir o modelo do Ollama utilizado e ajustar as diretrizes do sistema:

```python
MODELO_LLAMA = 'llama3:latest'  # Modelo a ser utilizado no Ollama

PROMPT_SISTEMA = (
    "Você é um assistente pessoal amigável e prestativo no WhatsApp. "
    "Responda de forma direta, natural e curta. "
    "Não use formatações complexas nem markdown exagerado."
)

```

---

## 💻 Como Usar

1. Certifique-se de que o **Ollama** está em execução na sua máquina.
2. Inicie o script do bot:
```bash
python3 bot.py

```


3. Na **primeira execução**, uma janela do Chrome será aberta no WhatsApp Web.


4. Escaneie o **QR Code** com o seu aplicativo do WhatsApp.
5. Após a conexão, o bot salvará a sessão na pasta `./whatsapp_session` e começará a monitorar e responder novas mensagens automaticamente.



---

## ⚠️ Observações Importantes

* **Automação de Interface:** Alterações recentes no layout ou atualizações do WhatsApp Web podem impactar o funcionamento dos seletores DOM.


* **Uso e Políticas:** Certifique-se de respeitar os Termos de Serviço do WhatsApp ao utilizar ferramentas de automação.

---

## 📄 Licença

Este projeto é focado em estudos e automações pessoais. Sinta-se à vontade para modificar e contribuir!
