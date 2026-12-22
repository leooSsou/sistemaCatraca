# Plano de Arquitetura e Instruções de Execução — sistemaCatraca

> **Objetivo deste documento:** Servir como especificação de referência e runbook passo a passo para continuar o desenvolvimento e a implantação diretamente na máquina Windows 11 da recepção do restaurante.

---

## 1. Contexto e Requisitos Confirmados

- **Local:** Restaurante aberto ao público de uma rede de hotéis em Feira de Santana (BA).
- **Cenário:** Migração do sistema antigo **Controle na Mão** para o **Mogo Online**, que não possui integração nativa com catraca.
- **Equipamento:** Computador com **Windows 11** na recepção/caixa.
- **Equipe:** **1 única pessoa** opera entrada, caixa (Mogo) e saída no mesmo PC.
- **Sentido controlado:** **Apenas saída** (entrada livre).
- **Catraca:** **Henry 7x** (confirmar modelo exato, placa e firmware na máquina), conectada via **rede TCP/IP**, equipada com **urna coletora** para recolher comandas.
- **Comandas:** Possuem **código de barras impresso** e **chip RFID interno**.
- **Leitor de código de barras USB:** Já disponível na máquina e **dedicado exclusivamente ao controle da catraca** (não será usado para digitar no Mogo).
- **Ambiente legado:** As pastas e configurações do **Controle na Mão** permanecem instaladas na máquina Windows 11 e podem fornecer IP, porta, protocolo e eventualmente mapeamento de cartões.

---

## 2. Arquitetura Proposta

Um aplicativo local leve, sem dependência de internet, estruturado em 5 componentes:

1. **Serviço em segundo plano + ícone na bandeja (System Tray):**
   - Inicia automaticamente com o Windows 11.
   - Mantém operação discreta sem roubar foco do Mogo.
   - Reconexão automática caso a catraca reinicie ou a rede oscile.
2. **Banco de dados local (SQLite):**
   - Zero dependência de servidor externo ou internet.
   - Tabelas principais: `comandas`, `movimentacoes` e `configuracoes`.
3. **Driver TCP/IP Modo Online (Henry 7x):**
   - Conecta ao IP/porta configurados na catraca (padrão de fábrica Henry: porta `3000`; alguns modelos/conversores usam `1001`).
   - Em modo online, recebe o evento de leitura da urna contendo o ID do chip RFID, consulta o SQLite local e responde em milissegundos: **liberar saída + acionar urna** ou **bloquear + exibir mensagem no visor** (ex.: *"Procure o caixa"*).
4. **Captura exclusiva do leitor USB em segundo plano:**
   - **Plano A (recomendado):** Configurar o leitor USB em modo **Serial Virtual (USB-COM)** para que o Windows não o trate como teclado e o serviço receba os bipes silenciosamente, sem jamais digitar nada dentro do Mogo.
   - **Plano B (caso o leitor não suporte USB-COM):** Captura exclusiva por ID do dispositivo USB (VID/PID / Raw Input) filtrando apenas o leitor dedicado.
5. **Mini-painel / janela discreta (aberta sob demanda):**
   - Status de conexão com a catraca (online/offline).
   - Contador de comandas atualmente `EM_USO` e `LIBERADA`.
   - Tela de **Pareamento** (Código de Barras ↔ Chip RFID da urna).
   - Botão de **Liberação Manual** com registro de motivo (cadeirante, criança, fornecedor, desistência, etc.).
   - Histórico/auditoria de movimentações.

---

## 3. Fluxo Operacional e Máquina de Estados das Comandas

```text
DISPONIVEL ──(1º bipe: chegada)──► EM_USO ──(2º bipe: saída pós-pagamento)──► LIBERADA
    ▲                                                                             │
    └────────────────────(urna lê chip + giro confirmado)─────────────────────────┘
```

### Regras e Casos de Borda Obrigatórios

- **Bloqueio de saída sem liberação:** Se uma comanda `EM_USO` ou `DISPONIVEL` for inserida na urna sem ter sido liberada no caixa, a catraca deve permanecer travada e exibir mensagem clara (ex.: *"Procure o caixa"*).
- **Duplo bipe acidental (debounce/cooldown):** Ignorar leituras repetidas da mesma comanda em um curto intervalo (ex.: 3–5 segundos configurável) para evitar que um clique/bipe duplo na chegada libere a comanda por engano.
- **Cliente que entrou e desistiu sem consumir:** Permitir liberar normalmente no 2º bipe ou via liberação manual/cancelamento registrado em log.
- **Liberação manual com motivo:** Disponível no painel para situações como cadeirante, criança, fornecedor, perda de comanda ou falha mecânica, gravando data/hora e motivo em `movimentacoes`.
- **Pareamento Código de Barras ↔ Chip RFID:** O UID do chip interno normalmente **não** é igual ao código de barras impresso. Deve existir fluxo simples para vincular ambos (ou importação direta caso o Controle na Mão já possua esse de-para salvo).
- **Reconexão automática:** Se a catraca ou o switch piscarem energia/rede, o serviço deve restabelecer o socket TCP/IP automaticamente e registrar o evento em log.
- **Contingência física:** Verificar e documentar onde fica a botoeira/chave física de emergência da catraca para situações em que o PC esteja indisponível.

---

## 4. Roteiro de Execução na Máquina Windows 11 (Instruções para o Agente)

Ao abrir este repositório no computador Windows 11 da recepção, siga as fases abaixo **nesta ordem**:

### Fase 1 — Diagnóstico (somente leitura)

> Não alterar, parar nem remover nada do sistema antigo nesta fase.

1. **Inspecionar pastas, configurações e logs do Controle na Mão:**
   - Localizar IP da catraca, porta TCP (`3000`, `1001` ou customizada), modelo/versão de protocolo Henry 7x/8x, senha/parâmetros e eventual tabela/arquivo de mapeamento de comandas.
   - Verificar se há DLLs/SDK da Henry já presentes no disco.
2. **Listar serviços e processos ativos:**
   - Identificar qual serviço ou executável antigo mantém conexão com a catraca.
3. **Inspecionar o leitor de código de barras USB:**
   - Listar dispositivos USB/HID e portas COM disponíveis (`VID`, `PID`, fabricante, modelo).
4. **Checar ambiente Windows 11:**
   - Verificar placa de rede / IP local da máquina e sub-rede da catraca.
   - Verificar runtimes instalados (Python, .NET, etc.).
   - Verificar regras relevantes do Firewall do Windows.

### Fase 2 — Prova de Conceito com a Catraca (Hardware Primeiro)

> Executar **fora do horário de pico** do restaurante.

1. Fazer backup/anotação da configuração original do serviço antigo do Controle na Mão.
2. **Pausar temporariamente** o serviço antigo de catraca (a Henry 7x normalmente aceita apenas **1 conexão online por vez**).
3. Validar conectividade de rede (`ping` e conexão TCP na porta descoberta).
4. Executar um script mínimo de teste para:
   - Receber e imprimir o pacote bruto enviado pela catraca ao inserir **1 comanda** na urna (capturar formato real do chip RFID).
   - Validar o comando de **liberação de saída + recolhimento na urna** com mensagem no visor.
   - Validar o comando de **bloqueio** com mensagem no visor.
   - Registrar os detalhes confirmados do protocolo (framing, checksum, códigos de sentido e relês).

### Fase 3 — Leitor USB em Segundo Plano (Sem Interferir no Mogo)

1. Testar/configurar o leitor USB em modo **Serial Virtual (USB-COM)** (Plano A). Se o modelo não suportar, validar captura exclusiva por dispositivo USB (Plano B).
2. Confirmar que ao bipar uma comanda com o Bloco de Notas ou o Mogo em foco **nenhum texto é digitado** na tela ativa.
3. Capturar e registrar o formato exato do código de barras lido e comparar com o ID do chip RFID lido pela urna na Fase 2.

### Fase 4 — Desenvolvimento e Instalação Local

1. Definir a stack mais leve e estável com base nos runtimes encontrados na Fase 1 (ex.: Python ou C#/.NET).
2. Implementar banco **SQLite** com as tabelas:
   - `comandas` (`id`, `codigo_barras`, `codigo_chip`, `status`, `atualizado_em`, `ativo`)
   - `movimentacoes` (`id`, `comanda_id`, `evento`, `origem`, `motivo`, `criado_em`)
   - `configuracoes` (`chave`, `valor`) — armazenar IP, porta, timeouts e parâmetros localmente (fora do Git).
3. Implementar o motor de regras (máquina de estados + debounce de duplo bipe).
4. Implementar o serviço de bandeja do Windows 11 (*System Tray*) com:
   - Notificações sonoras distintas e avisos visuais discretos (entrada vs. saída liberada vs. erro/desconhecida).
   - Painel rápido (status da catraca, comandas abertas, pareamento/importação, histórico e liberação manual).
   - Logs rotacionados em arquivo local.
5. Configurar **inicialização automática** junto com o Windows 11 (e política de reinício em caso de falha).

### Fase 5 — Testes de Virada e Contingência

Executar e validar o checklist completo antes de liberar para operação diária:

- [ ] **Entrada (1º bipe):** comanda muda de `DISPONIVEL` → `EM_USO` com som/aviso discreto.
- [ ] **Bloqueio sem pagamento:** inserir comanda `EM_USO` na urna mantém catraca travada e mostra mensagem no visor.
- [ ] **Saída (2º bipe):** comanda muda de `EM_USO` → `LIBERADA` com som/aviso diferente.
- [ ] **Giro e recolhimento:** inserir comanda `LIBERADA` na urna libera o giro, recolhe o cartão e retorna status para `DISPONIVEL`.
- [ ] **Duplo bipe acidental:** dois bipes rápidos na mesma comanda não liberam a saída indevidamente.
- [ ] **Desistência / cliente sem consumo:** fluxo de liberação funciona e fica registrado em auditoria.
- [ ] **Liberação manual:** funciona pelo painel e exige/registra motivo.
- [ ] **Isolamento do Mogo:** bipar comandas nunca digita caracteres dentro do Mogo.
- [ ] **Queda de rede / reinício da catraca:** reconexão automática sem intervenção humana.
- [ ] **Reinício do PC:** aplicação sobe automaticamente na bandeja e reconecta à catraca.
- [ ] **Serviço antigo desativado:** confirmar que o serviço de catraca do Controle na Mão não reinicia junto com o Windows para não disputar a porta da Henry 7x.
- [ ] **Contingência documentada:** equipe orientada sobre como acionar a liberação manual/emergência.

---

## 5. Boas Práticas e Cuidados Operacionais

- **Não interferir no Mogo:** todo o desenvolvimento e a operação do leitor devem preservar o foco e a estabilidade do sistema de PDV.
- **Testar fora do horário de pico:** pausas no serviço antigo e testes físicos da catraca devem ocorrer com o salão vazio ou em janela tranquila.
- **Backup antes de alterar serviços legados:** documentar estado inicial, caminho do executável e configuração antes de desabilitar qualquer serviço do Controle na Mão.
- **Segurança no Git:** nunca versionar arquivos com senhas, tokens, IPs internos sensíveis, bancos `.db`/`.sqlite` ou logs de operação (já protegidos pelo `.gitignore`).
