name: assets-2d-core
description: "Leis, contratos e gates do pipeline de assets 2D. Carregue ANTES de qualquer tarefa de arte: style_bible, asset_spec, manifest, QA, retry e cota de geradores gratuitos."
Núcleo obrigatório
Leis
L1 Sem style_bible aprovada, nao gere nada.
L2 Sem referencia-mestre aprovada, nao gere nada. Toda geracao e img2img ancorado.
L3 Uma familia por passada. Um sistema por vez.
L4 A IA propoe, o humano decide. Criatividade nao e delegada.
L5 O que e deterministico e codigo (tools/assetkit.py), nunca prompt.
L6 Todo asset tem asset_spec com criterios de aceite ANTES de gerar.
L7 Reprovou = correcao dirigida pelo campo "fix" do laudo. Max 3 tentativas. Nunca reroll cego.
L8 Toda geracao registra provenance (provider, prompt_id, reference, licenca) em ledger.jsonl.
Contratos
contracts/style_bible.json | contracts/asset_spec.json | contracts/manifest.json
Validar: python tools/validate.py <style_bible|asset_spec|manifest> <arquivo>
Gates (parada obrigatoria)
G1 estilo/paleta/grid | G2 referencia-mestre | G3 aceite em zoom de jogo.
Só avance com approval.status == "approved" e nome do aprovador. Na dúvida, PERGUNTE.
Cota
Leia ledger.jsonl antes de gerar. Erro de cota => camada C (assetkit) ou D (manual) e avisar o humano.
Nunca troque de provedor dentro da mesma família.
Proibido
Upscale de pixel art, anti-aliasing, gradiente, texto na imagem, gerar sem spec,
escrever em assets/ sem QA "pass", aceitar asset por cansaço.
