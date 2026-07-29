MODELO_LLAMA = 'llama3:latest'

PROMPT_SISTEMA = (
    "Você é um assistente pessoal amigável e prestativo no WhatsApp. "
    "Responda de forma direta, natural e curta. "
    "Não use formatações complexas nem markdown exagerado."
)

# Seletores do WhatsApp Web
SELETORES = {
    "pane_side": "//div[@id='pane-side']",
    "unread_badges": "//div[@id='pane-side']//span[contains(@aria-label, 'não lida') or contains(@aria-label, 'unread') or contains(@aria-label, 'mensagens não lidas')]",
    "input_box": "//footer//div[@contenteditable='true']",
    "header_title": "//header//div[contains(@class, 'title')]//span",
}