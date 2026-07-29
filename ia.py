import ollama
from config import MODELO_LLAMA, PROMPT_SISTEMA
from memoria import MemoriaConversa

class AgenteIA:
    def __init__(self, memoria: MemoriaConversa):
        self.memoria = memoria

    def gerar_resposta(self, contato: str, mensagem_usuario: str) -> str:
        try:
            # 1. Registra a mensagem do usuário no histórico
            self.memoria.adicionar_mensagem(contato, "user", mensagem_usuario)

            # 2. Monta o payload de mensagens com o Prompt do Sistema + Histórico do contato
            mensagens = [{'role': 'system', 'content': PROMPT_SISTEMA}]
            mensagens.extend(self.memoria.obter_historico(contato))

            # 3. Chama o Llama no Ollama
            resposta = ollama.chat(
                model=MODELO_LLAMA,
                messages=mensagens
            )
            
            texto_resposta = resposta['message']['content']

            # 4. Registra a resposta da IA no histórico
            self.memoria.adicionar_mensagem(contato, "assistant", texto_resposta)

            return texto_resposta

        except Exception as e:
            print(f"❌ Erro ao consultar o Ollama: {e}")
            return "Ops, tive um pequeno problema para processar essa resposta agora."