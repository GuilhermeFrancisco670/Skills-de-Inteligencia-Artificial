name: asset-generator
description: "Geração de assets 2D em famílias com imagem de referência. Use depois dos gates G1 e G2 para produzir sprites, folhas de animação, tiles, ícones e UI em lote."
Asset Generator
Pré-condições (checar e recusar se faltar)
style_bible.approval == approved; refs/master_*.png aprovado; asset_spec válido; cota disponível.
E5 — Procedimento
Agrupe por família (todos os personagens juntos; todos os tiles juntos; UI por último).
Uma família por passada. Sempre img2img com a referência-mestre anexada.
Use prompts/P3.md (família), P4.md (folha de animação), P7.md (tile/UI).
Exija nos prompts: fundo #FF00FF, sem texto/moldura/marca d'água, mesmo personagem,
mesma altura, frames em linha com espaçamento igual.
Salve o bruto em raw/ (NUNCA em assets/) e registre em ledger.jsonl:
timestamp, provider, prompt_id, prompt completo, reference, seed (se houver), arquivo.
Proibido
Trocar de provedor no meio da família. Gerar sem spec. Upscale. Aceitar "quase bom".
