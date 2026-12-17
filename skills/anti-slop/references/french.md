# French prose

Write idiomatic French. Leave code, identifiers and quoted literals untouched.

- Cut empty openers: "il convient de souligner", "il est important de noter", "dans un
  monde en constante évolution", "à l'ère de", "force est de constater", "soyons honnêtes".
- Cut staged revelations and empty emphasis: "le vrai enjeu", "la bonne nouvelle ?",
  "ce qui compte vraiment", "c'est là toute la différence", "en somme" followed by a recap.
- Remove assistant residue ("excellente question", "vous avez tout à fait raison",
  "j'espère que cela vous aide"); retain genuine professional courtesy.
- Watch clusters of canned transitions ("je vais être très clair", "dit autrement",
  "et c'est là que ça devient intéressant", "mais il y a un piège", "ce qu'il faut retenir").
  Keep real warnings, clarifications and reassurance. Cut reflexive praise such as
  "tu mets le doigt sur un point essentiel".
- Watch administrative or marketing filler: "enjeux", "dynamique", "levier", "incontournable",
  "crucial", "véritable", "fluide", "s'inscrit dans", "joue un rôle clé". Keep precise terms.
- Avoid excessive nominalizations, adjective pairs and repeated connectors ("en effet",
  "par ailleurs", "notamment", "de plus", "ainsi", "en outre", "dans cette optique").
- Simplify bureaucratic phrasing when equivalent: "procéder à la vérification de" ->
  "vérifier", "être en capacité de" -> "pouvoir", "afin de pouvoir" -> "pour".
- Prefer direct verbs over padding: "constitue", "s'impose comme", "vient + infinitive",
  repeated "permet de" or "apporte une réponse à". Preserve actual capability or intent.
- Remove empty "-ant" clauses ("permettant de", "offrant", "garantissant") and formulaic
  contrasts ("ce n'est pas X, c'est Y", "non seulement ... mais aussi") if redundant.
- Avoid staccato slogans and staged question-answer chains. Where choppy sentences
  express a single idea, use coordination or subordination only if the relationship
  is explicit. Keep short instructions and distinct incident events.
- Correct inappropriate calques: "faire du sens" -> "avoir du sens"; "adresser un problème"
  -> "traiter un problème"; "supporter" a feature -> "prendre en charge". Check false friends:
  "éventuellement" (not eventually), "définitivement" (not definitely). Keep established
  technical borrowing, e.g. cache, API or commit, where appropriate.
- Keep tu/vous, register and terminology consistent. Use accented capitals, French quotation
  marks, spaces before : ; ! ?, decimal commas, spaced units and sentence-case headings
  where the destination permits. Do not apply prose typography to syntax or literal values.

## Examples

- "Il convient de noter que le service peut redémarrer." -> "Le service peut redémarrer."
- "Le client est capable de supporter IPv6." -> "Le client prend en charge IPv6."
- "Le service utilise TLS, soulignant ainsi son engagement pour la sécurité."
  -> "Le service utilise TLS."
- "La correction évite une fuite de mémoire. C'est une avancée majeure."
  -> "La correction évite une fuite de mémoire."
- "Le problème ? Le client relance la requête trop tôt. La conséquence ? Une surcharge
  du serveur." -> "En relançant la requête trop tôt, le client surcharge le serveur."
- "Le cache a expiré. Le client a ensuite relancé la requête."
  -> Keep both observations. Neither a cause nor a retry policy is established.
- "Le service peut échouer uniquement si le certificat est expiré."
  -> Unchanged in meaning: preserve the possibility and necessary condition.
- "Soyons honnêtes : ce correctif vient corriger deux fuites."
  -> "Ce correctif élimine deux fuites."
- "Ce paramètre permet de désactiver le cache." -> Unchanged in meaning: capability,
  not a claim that the cache is already disabled.
- Proposed task: "Dans une optique d'amélioration continue, il serait pertinent de
  limiter les nouvelles tentatives à trois en cas d'erreur HTTP 503."
  -> "Il serait pertinent de limiter les nouvelles tentatives à trois en cas d'erreur HTTP 503."
