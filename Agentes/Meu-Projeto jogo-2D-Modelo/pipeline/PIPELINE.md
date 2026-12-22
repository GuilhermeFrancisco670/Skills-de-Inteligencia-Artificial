## **As 8 leis (o que tira a sorte do processo)**

| Lei | Origem |
| --- | --- |
| **L1** Nada é gerado sem **aprovação**`style_bible.json` | Magma: "Como Eu Crio a DIREÇÃO DE ARTE dos Meus Jogos USANDO IA!" + especificação de estilo escrito antes de gerarwww.saascounter.com |
| **L2** Nada é gerado sem **referência-mestre** ; toda geração está ancorada em imagem (img2img) | Chong-U: skills `retro-diffusion`/ `animated-spritesheets`partem de *uma imagem de referência* ( fonte) |
| **L3 Uma família por passada** , um sistema por vez | Chong-U: "Um sistema por passe" / "Jogar após cada mudança" ( fonte)) |
| **L4** A IA propõe, **você decide** — criatividade não é delegada | Magma: "Criando Assets 2D Com IA SEM Delegar CRIATIVIDADE" ( canal) |
| **L5** O que é determinístico é **código, nunca prompt** (paleta, grid, pivot, corte, atlas) | Magma: série "Como Criar FERRAMENTAS Usando IA pros SEUS JOGOS" + playbook do Chong-U: *pipeline repetível, não prompt sortudo* |
| **L6** Todo ativo tem **como objetivo o óleo direcionado antes** de ser gerado (spec-first) | Chong-U: `/premise → /mockups → /kickoff → /slice → /techart`com parada para checagem ( fonte) |
| **L7** Reprovação → **Correção direcionada** , nunca reroll cego. Máx. 3 esforço, depois escala para você | Inferência minha a partir dos 3 defeitos nomeados por ele (mixels / frame bleed / frame drift) |
| **L8** Todo ativo tem **proveniência** (provedor, prompt, referência, licença) | Boa prática de auditoria e de direitos comerciaiswww.saascounter.com |

## **Os 6 agentes**

| Agente | Faz | Entrega |
| --- | --- | --- |
| `asset-lead` | Entrevista você, rotaia, controle portões e cota | `project_brief.json`,`ledger.jsonl` |
| `art-director` | Estilo, paleta, grade, referência-mestre | `style_bible.json`,`refs/master_*.png` |
| `asset-generator` | Prompts e geração em famílias | `raw/*.png`+ procedência |
| `sprite-tech` | Normalização determinística, atlas, manifesto | `assets/*.png`,`manifest.json` |
| `asset-auditor` | QA de máquina + QA visual, laudo e correção direcionada | `qa/*.json`,`previews/*.gif` |
| `engine-integrator` | Importe um motor, teste em zoom de jogo | evidência (captura de tela/GIF) + configurações de importação |

## **As 9 etapas**

| # | Etapa | Entrada | Regra dura | Saída | Aceite objetivo |
| --- | --- | --- | --- | --- | --- |
| **E1** | **Entrada** | sua ideia | O agente **pergunta** estilo, perspectiva, motor, tipos de ativos, resolução base, orçamento | `project_brief.json` | pergunta em branco |
| **E2** | **Bíblia de Estilo** | breve | paleta **fechada** (4–64 núcleos hexadecimais), grade, luz, contorno, lista de proibições | `style_bible.json` | `validate.py style_bible`= válido → **🚦G1 humano** |
| **E3** | **Referência-mestre** | Bíblia | 1 key art + 1 *turnaround* do personagem, fundo magenta`#FF00FF` | `refs/master_*.png` | você aprova por escrito → **🚦G2** |
| **E4** | **Ficha técnica** | bíblia + mestre | um `asset_spec`por ativo, com frames, pivot, tolerâncias | `specs/*.json` | `validate.py asset_spec`= válido |
| **E5** | **Geração em família** | especificação + mestre | img2img ancorado; **1 família/passada** ; **não trocater de provedor dentro da família** ; verificar cota antes | `raw/*.png`+ log | arquivo existe + proveniência completa |
| **E6** | **Normalização** | bruto | chroma key → bbox → **escala única** → pivot → paleta → alfa binário | `assets/*.png` | `assetkit normalize`sem erro |
| **E7** | **QA duplo** | ativos | máquina (9–11 verificações) **+** visual (VLM/humano). Reprovou → Correção Direcionada (máx 3) | `qa/*.json`, GIF | `verdict: pass`(saída 0) |
| **E8** | **Empacotamento** | aprovações de ativos | atlas + manifesto com `pivot`, `display_size`, **separados**`collider` | `manifest.json` | `validate.py manifest`= válido |
| **E9** | **Óleo em jogo** | manifesto | ver sem **zoom real de gameplay** , não em 100% | Captura de tela/GIF | **🚦G3 humano** + registro |

> **Por que E9 existe:** o Magma tem um vídeo inteiro sobre o **dilema estético × legibilidade** e outro sobre coesão visual ( canal); o Chong-U manda **jogar a cada mudança** ( fonte). Ativo bonito ampliado e ilegível em 32 px é ativo reprovado.
> 

## **Política de repetição (o coração do "sem sorte")**

```markdown
reprovou → ler qa/<asset>.json → para cada check "fail", executar o campo "fix"
         → tentativa 1: correção dirigida no MESMO provedor, MESMA referência
         → tentativa 2: mudar só a variável citada (pose/enquadre/contraste)
         → tentativa 3: fallback determinístico (camada C) ou retoque manual
         → ainda falhou: PARAR, escrever bloqueio em ledger.jsonl e perguntar ao humano
PROIBIDO: reroll cego, trocar de modelo no meio da família, "aceitar por cansaço".
```

## **Defeito → causa → Correção**

| Defeito | Causa típica | Correção dirigida | Doe |
| --- | --- | --- | --- |
| **Mixels** (pixel falso) | modelo generalista "imita" pixel art | reduzir ao grid nativo + quantizar; ou gerador de pixel real | sprite-tech |
| **Sangria da moldura** | frames colados naicas | calha ≥1 px + refatiar por bbox | gerador |
| **Deslocamento de quadro** | cada frame escalado/posicionado diferente | escala única + pivot fixo (código) | sprite-tech |
| **Halo colorido** | fundo removido por tolerância baixa | chroma key com Flood-fill de borda + requantizar | sprite-tech |
| **Deslocamento de paleta** | modelo inventa cores | paleta travada + quantização obrigatória | sprite-tech |
| **Moldura em tile** | IA desenha "cartão" em vez de azulejo | prompt sem borda + teste 3×3 | gerador |
| **UI ilegível** | contraste em tamanho real | teste no zoom de jogo, silhueta/contraste | auditor |
| **Personagem genérico** | prompt sem direção | voltar ao G2 e refazer a referência-mestre | diretor de arte |

## **Orçamento: apenas geradores gratuitos (B4)**

Estratégia em **4 camadas** , com fallback sempre disponível:

- **A — Generalista grátis** (Nano Banana no app Gemini, GPT Image no ChatGPT free): arte principal, conceito, cenários, UI.
- **B — Especialista em pixel**(PixelLab / Retro Diffusion, créditos/planos grátis): sprites e folhas de animação quando houver cota.
- **C — Determinístico local, custo zero** ( `assetkit.py` ): grade, paleta, pivô, atlas, QA. **Sempre funciona.**
- **D — Retoque manual** (Pixelorama / LibreSprite / Krita, grátis): 1–2 pixels que a máquina não resolve.

⚠️ **Regra de cota escrita na habilidade:** os limites gratuitos **mudam constantemente** — há relatos de limites diários diferentes por conta/plano no Nano Banana gensoai.io e o Nano Banana Pro não estava no nível gratuito da API em 2026 www.aifreeapi.com . Portanto o agente **nunca assume um número fixo** : ele lê ledger.jsonl, registra cada geração e, ao receber erro de cota, **cai para a camada C/D** **e avisa você** — em vez de ficar rerollando (que é exatamente o comportamento "loteria" que queremos matar).

## Métricas do processo (para melhorar o fluxo, não o prompt)

`taxa_aprovacao_1a_passada`, `retrabalho_por_familia`, `geracoes_por_asset_aprovado`, `top_3_checks_reprovados`. Se um check reprova >30% das vezes, **a regra ou o prompt está errado** — não o modelo.