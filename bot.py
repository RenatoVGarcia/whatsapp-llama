import time
import ollama
from playwright.sync_api import sync_playwright
from config import MODELO_LLAMA, PROMPT_SISTEMA, SELETORES
from memoria import MemoriaConversa

def perguntar_llama(memoria: MemoriaConversa, contato: str, mensagem_usuario: str) -> str:
    """Envia o texto recebido para o Ollama mantendo o contexto histórico do contato."""
    try:
        memoria.adicionar_mensagem(contato, "user", mensagem_usuario)

        mensagens = [{'role': 'system', 'content': PROMPT_SISTEMA}]
        mensagens.extend(memoria.obter_historico(contato))

        resposta = ollama.chat(
            model=MODELO_LLAMA,
            messages=mensagens
        )
        
        texto_resposta = resposta['message']['content']
        memoria.adicionar_mensagem(contato, "assistant", texto_resposta)

        return texto_resposta

    except Exception as e:
        print(f"❌ Erro no Ollama: {e}")
        return "Desculpe, tive um problema ao processar sua resposta."

def extrair_nome_contato(page) -> str:
    """Extrai o nome do contato do chat ativo no painel principal (#main)."""
    try:
        # Tenta no cabeçalho do chat principal (#main header)
        header = page.locator("#main header").first
        if header.count() > 0:
            spans = header.locator("span[title], span[dir='auto']").all()
            for span in spans:
                texto = span.inner_text().strip()
                if texto and not any(s in texto.lower() for s in ["online", "visto", "digitando", "clique aqui"]):
                    return texto.split("\n")[0]
    except Exception:
        pass

    try:
        nome_el = page.query_selector(SELETORES["header_title"])
        if nome_el:
            return nome_el.inner_text().strip()
    except Exception:
        pass

    return "Contato Desconhecido"

def extrair_ultima_mensagem_recebida(page) -> str | None:
    """
    Estratégia robusta para extrair a última mensagem recebida (message-in).
    """
    try:
        # Busca por todas as bolhas de mensagens recebidas
        mensagens_in = page.locator("#main div.message-in, #main div[data-id*='false_']").all()

        if not mensagens_in:
            # Fallback: tenta buscar por seletores legados de mensagens
            mensagens_in = page.locator("#main div[data-pre-plain-text]").all()

        if not mensagens_in:
            return None

        # Pega o último elemento da lista de mensagens recebidas
        ultima_msg_el = mensagens_in[-1]

        # 1. Tenta extrair da área com texto selecionável/copiável
        texto_el = ultima_msg_el.locator("span.selectable-text, div[copyable-text='true'], span._ao3e").first
        if texto_el.count() > 0:
            texto = texto_el.inner_text().strip()
            if texto:
                return texto

        # 2. Se não achou span específico, pega todo o texto do container da mensagem
        raw_text = ultima_msg_el.inner_text().strip()
        if raw_text:
            linhas = [l.strip() for l in raw_text.split("\n") if l.strip()]
            # Remove o horário no final se houver (ex: "14:30")
            if len(linhas) > 1 and (":" in linhas[-1] or len(linhas[-1]) <= 5):
                return " ".join(linhas[:-1])
            return " ".join(linhas)

        return None

    except Exception as e:
        print(f"⚠️ Erro ao tentar extrair mensagem: {e}")
        return None

def enviar_mensagem(page, texto: str) -> bool:
    """Digita e envia a mensagem na caixa de texto do WhatsApp Web."""
    try:
        caixa_texto = page.wait_for_selector(SELETORES["input_box"], timeout=5000)
        if caixa_texto:
            caixa_texto.focus()
            caixa_texto.fill(texto)
            time.sleep(0.5)
            page.keyboard.press("Enter")
            return True
    except Exception as e:
        print(f"❌ Erro ao enviar mensagem: {e}")
    return False

def processar_chat_atual(page, memoria: MemoriaConversa, ultimas_respondidas: dict, contato_sugerido: str = None):
    """Lê e responde novas mensagens na conversa atual."""
    contato = extrair_nome_contato(page)
    
    if contato == "Contato Desconhecido" and contato_sugerido and contato_sugerido != "Contato Desconhecido":
        contato = contato_sugerido

    if contato == "Contato Desconhecido":
        print("⚠️ Não foi possível identificar o nome do contato no chat aberto.")
        return False

    msg = extrair_ultima_mensagem_recebida(page)
    if not msg:
        print(f"⚠️ Não foi possível ler o texto da última mensagem de [{contato}]. (Pode ser áudio, imagem ou sticker)")
        return False

    msg_id = f"{contato}_{msg}"

    if ultimas_respondidas.get(contato) != msg_id:
        print("\n" + "─"*60)
        print(f"📩 MENSAGEM RECEBIDA DE [{contato}]:")
        print(f"👉 Assunto/Texto: \"{msg}\"")

        # Marca como respondida para não repetir
        ultimas_respondidas[contato] = msg_id

        print("🧠 Consultando Llama 3.2 (com memória)...")
        resposta = perguntar_llama(memoria, contato, msg)

        print(f"🤖 Resposta gerada para [{contato}]:")
        print(f"👉 \"{resposta}\"")

        print(f"📤 Enviando resposta no chat de [{contato}]...")
        if enviar_mensagem(page, resposta):
            print(f"✅ Resposta enviada com sucesso para [{contato}]!")
            print("─"*60 + "\n")
            return True
        else:
            print(f"❌ Falha ao tentar enviar a resposta para [{contato}].")
            return False
    else:
        return True

def main():
    memoria = MemoriaConversa(limite_historico=10)
    ultimas_respondidas = {}

    with sync_playwright() as p:
        print("🚀 Iniciando navegador Chrome...")
        browser = p.chromium.launch_persistent_context(
            user_data_dir="./whatsapp_session",
            headless=False,
            args=["--no-sandbox", "--disable-setuid-sandbox"]
        )

        page = browser.pages[0] if browser.pages else browser.new_page()
        page.goto("https://web.whatsapp.com")

        print("⌛ Aguardando carregamento do WhatsApp Web...")
        page.wait_for_selector(SELETORES["pane_side"], timeout=120000)
        print("✅ WhatsApp conectado com sucesso!")
        
        print("\n" + "="*60)
        print("🤖 BOT LLAMA ATIVO — MONITORANDO CONVERSAS...")
        print("="*60 + "\n")

        try:
            while True:
                # 1. Tenta processar o chat que já está visível na tela no momento
                processar_chat_atual(page, memoria, ultimas_respondidas)

                # 2. Busca notificações de mensagens não lidas no painel lateral
                try:
                    # Encontra os badges de notificação
                    unread_spans = page.locator("#pane-side span[aria-label*='não lida'], #pane-side span[aria-label*='unread']").all()

                    if unread_spans:
                        print(f"🔔 {len(unread_spans)} notificação(ões) não lida(s) encontrada(s)!")

                        for span in unread_spans:
                            try:
                                # Tenta subir no DOM até a célula do chat na lista lateral
                                chat_row = span.locator("xpath=ancestor::div[@role='listitem'] | ancestor::div[contains(@class, 'lh9442q3')]").first

                                nome_contato = "Contato Desconhecido"
                                if chat_row.count() > 0:
                                    title_el = chat_row.locator("span[title]").first
                                    if title_el.count() > 0:
                                        nome_contato = title_el.inner_text().strip()

                                print(f"📂 Abrindo conversa com: [{nome_contato}]...")

                                # Clica para abrir o chat
                                if chat_row.count() > 0:
                                    chat_row.click()
                                else:
                                    span.click()

                                time.sleep(2.5)  # Aguarda carregar as mensagens na tela

                                # Tenta ler e responder o chat que acabou de ser aberto
                                processar_chat_atual(page, memoria, ultimas_respondidas, contato_sugerido=nome_contato)
                                time.sleep(1)

                            except Exception as inner_e:
                                print(f"⚠️ Erro ao tentar abrir notificação específica: {inner_e}")

                except Exception as e:
                    pass

                time.sleep(2)

        except KeyboardInterrupt:
            print("\n🛑 Bot encerrado manualmente pelo terminal.")

if __name__ == "__main__":
    main()