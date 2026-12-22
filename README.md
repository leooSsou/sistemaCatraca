# sistemaCatraca

Sistema local leve para controle da catraca **Henry 7x** (com urna coletora) rodando em segundo plano no Windows 11 da recepção/caixa de um restaurante aberto ao público de uma rede de hotéis em Feira de Santana (BA), operando em paralelo ao **Mogo Online**.

## Problema

Durante a migração do sistema **Controle na Mão** para o **Mogo Online**, identificou-se que a versão online do Mogo não possui integração nativa com a catraca física. Este projeto resolve o controle de saída localmente, sem depender de internet e sem atrapalhar o uso do Mogo no mesmo computador.

## Resumo do Ambiente

- **Sistema operacional:** Windows 11 (máquina única na recepção/caixa)
- **Operação:** 1 pessoa realizando entrada, fechamento no Mogo e liberação da saída
- **Controle da catraca:** Somente na **saída** (com urna coletora)
- **Catraca:** Henry 7x (a confirmar modelo/firmware exato na máquina), conectada via rede (**TCP/IP**)
- **Comandas:** Código de barras impresso + chip RFID interno
- **Leitor USB:** Exclusivo para o controle da catraca (não usado para digitar no Mogo)
- **Legado no PC:** Pastas e configurações do *Controle na Mão* ainda presentes na máquina (úteis para diagnóstico de IP, porta e protocolo)

## Fluxo Simplificado da Operadora

1. **Chegada do cliente (1º bipe):** a operadora bipa a comanda no leitor USB exclusivo. O sistema registra a comanda como `EM_USO` e emite um feedback sonoro/visual discreto.
2. **Pagamento no Mogo:** feito normalmente pela operadora, sem precisar alternar janelas.
3. **Saída do cliente (2º bipe):** após concluir o pagamento, a operadora bipa a comanda novamente. O sistema marca a comanda como `LIBERADA` e avisa com som/notificação distinta.
4. **Urna da catraca:** o cliente deposita a comanda na urna; o sistema valida o chip em tempo real, libera o giro, confirma o recolhimento e devolve a comanda para `DISPONIVEL`.

## Como Puxar Este Projeto na Máquina Windows 11

```bash
git clone https://github.com/leooSsou/sistemaCatraca.git
cd sistemaCatraca
```

## Próximo Passo

Ao abrir este repositório na máquina Windows 11 da recepção, siga o roteiro técnico completo em [PLANO_E_INSTRUCOES.md](PLANO_E_INSTRUCOES.md) começando pela **Fase 1 — Diagnóstico (somente leitura)**.
