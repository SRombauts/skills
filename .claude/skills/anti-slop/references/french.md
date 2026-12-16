# French prose

Examples omit accents for repository compatibility. Write idiomatic, accented French in
output. Leave code, identifiers and quoted literals untouched.

- Cut empty openers: "il convient de souligner", "il est important de noter", "dans un
  monde en constante evolution", "a l'ere de", "force est de constater", "soyons honnetes".
- Cut staged revelations and empty emphasis: "le vrai enjeu", "la bonne nouvelle ?",
  "ce qui compte vraiment", "c'est la toute la difference", "en somme" followed by a recap.
- Remove assistant residue ("excellente question", "vous avez tout a fait raison",
  "j'espere que cela vous aide"); retain genuine professional courtesy.
- Watch clusters of canned transitions ("je vais etre tres clair", "dit autrement",
  "et c'est la que ca devient interessant", "mais il y a un piege", "ce qu'il faut retenir").
  Keep real warnings, clarifications and reassurance. Cut reflexive praise such as
  "tu mets le doigt sur un point essentiel".
- Watch administrative or marketing filler: "enjeux", "dynamique", "levier", "incontournable",
  "crucial", "veritable", "fluide", "s'inscrit dans", "joue un role cle". Keep precise terms.
- Avoid excessive nominalizations, adjective pairs and repeated connectors ("en effet",
  "par ailleurs", "notamment", "de plus", "ainsi", "en outre", "dans cette optique").
- Simplify bureaucratic phrasing when equivalent: "proceder a la verification de" ->
  "verifier", "etre en capacite de" -> "pouvoir", "afin de pouvoir" -> "pour".
- Prefer direct verbs over padding: "constitue", "s'impose comme", "vient + infinitive",
  repeated "permet de" or "apporte une reponse a". Preserve actual capability or intent.
- Remove empty "-ant" clauses ("permettant de", "offrant", "garantissant") and formulaic
  contrasts ("ce n'est pas X, c'est Y", "non seulement ... mais aussi") if redundant.
- Avoid staccato slogans and staged question-answer chains. Where choppy sentences
  express a single idea, use coordination or subordination only if the relationship
  is explicit. Keep short instructions and distinct incident events.
- Correct inappropriate calques: "faire du sens" -> "avoir du sens"; "adresser un probleme"
  -> "traiter un probleme"; "supporter" a feature -> "prendre en charge". Check false friends:
  "eventuellement" (not eventually), "definitivement" (not definitely). Keep established
  technical borrowing, e.g. cache, API or commit, where appropriate.
- Keep tu/vous, register and terminology consistent. Use accented capitals, French quotation
  marks, spaces before : ; ! ?, decimal commas, spaced units and sentence-case headings
  where the destination permits. Do not apply prose typography to syntax or literal values.

## Examples

- "Il convient de noter que le service peut redemarrer." -> "Le service peut redemarrer."
- "Le client est capable de supporter IPv6." -> "Le client prend en charge IPv6."
- "Le service utilise TLS, soulignant ainsi son engagement pour la securite."
  -> "Le service utilise TLS."
- "La correction evite une fuite de memoire. C'est une avancee majeure."
  -> "La correction evite une fuite de memoire."
- "Le probleme ? Le client relance la requete trop tot. La consequence ? Une surcharge
  du serveur." -> "En relancant la requete trop tot, le client surcharge le serveur."
- "Le cache a expire. Le client a ensuite relance la requete."
  -> Keep both observations. Neither a cause nor a retry policy is established.
- "Le service peut echouer uniquement si le certificat est expire."
  -> Unchanged in meaning: preserve the possibility and necessary condition.
- "Soyons honnetes : ce correctif vient corriger deux fuites."
  -> "Ce correctif elimine deux fuites."
- "Ce parametre permet de desactiver le cache." -> Unchanged in meaning: capability,
  not a claim that the cache is already disabled.
- Proposed task: "Dans une optique d'amelioration continue, il serait pertinent de
  limiter les nouvelles tentatives a trois en cas d'erreur HTTP 503."
  -> "Il serait pertinent de limiter les nouvelles tentatives a trois en cas d'erreur HTTP 503."
