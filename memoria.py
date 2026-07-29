class MemoriaConversa:
    def __init__(self, limite_historico: int = 10):
        # Estrutura: { "NomeContato": [ {"role": "user", "content": "..."}, {"role": "assistant", "content": "..."} ] }
        self.historico = {}
        self.limite_historico = limite_historico

    def obter_historico(self, contato: str) -> list:
        return self.historico.get(contato, [])

    def adicionar_mensagem(self, contato: str, role: str, content: str):
        if contato not in self.historico:
            self.historico[contato] = []
        
        self.historico[contato].append({"role": role, "content": content})
        
        # Mantém apenas as últimas N mensagens para não estourar a memória
        if len(self.historico[contato]) > self.limite_historico:
            self.historico[contato] = self.historico[contato][-self.limite_historico:]