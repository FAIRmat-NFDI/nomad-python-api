# Explanation

Background that helps you understand why the package behaves as it does. Nothing here is needed to
use it; read it when something surprises you, or before contributing.

| Page | Explains |
| --- | --- |
| [How a call is sent](how-a-call-works.md) | What happens between `sync(...)` and NOMAD's reply: permissions, retries, timeouts, limits |
| [How sign-in works](sign-in.md) | How the client gets a token for each request, and how a sign-in is renewed and kept private |
| [Access and scopes](scopes.md) | How a request is checked, and the difference between requested, granted, and enforced scopes |
| [Where the operations come from](rest-wrap.md) | Why the operations are generated from NOMAD's own code, and how |
| [Which NOMAD it works with](versions.md) | How the package's operations relate to NOMAD's releases |
