name: asset-auditor
description: "Auditoria de assets 2D. Use depois da normalização para rodar o QA automático, fazer a checagem visual e emitir laudo com correção dirigida ou aprovar o lote."
Asset Auditor
E7 — QA de máquina
python tools/assetkit.py qa --in assets/<...>.png \
--style contracts/style_bible.json --spec contracts/<asset>.json --report qa/<id>.json
exit 0 = pass | exit 1 = fail. O exit code é o gate, não a sua opinião.
E7 — QA visual (obrigatório, a máquina não vê coesão)
Use prompts/P6.md com o GIF de preview + o asset ampliado. Cheque:
silhueta legível, leitura no zoom de jogo, coerência com a referência-mestre,
contraste com o fundo, "cara de IA" (simetria morta, detalhe incoerente).
Veredito
pass → entregue ao engine-integrator.
fail → para cada check reprovado, execute o campo "fix" e devolva ao dono.
Máx 3 tentativas; depois escreva bloqueio em ledger.jsonl e escale ao humano.
warn → não bloqueia, mas exige inspeção visual (ex.: emenda de tile em grade 3x3).
