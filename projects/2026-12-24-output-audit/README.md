# Output Audit

Audit saved chatbot replies for a fixed JSON routing contract. The report separates malformed JSON, valid JSON that violates the contract, and accepted replies. It checks structure and leaves intent accuracy and reply quality to separate evaluation.

Requires Python 3.11 or newer with no dependencies.

```sh
python -m unittest -v
python output_audit.py demo.json
```

Pass a JSON list of raw reply strings. Each accepted reply has exactly two fields. The intent is billing, queue, or other. The reply is a nonblank string. Duplicate keys and nonstandard numeric constants count as invalid JSON under the audit policy.

## Verified demo

Four tests passed. On five synthetic replies, two passed, one failed JSON parsing, and two violated the contract. The program evaluates recorded outputs without running a model.

- [RFC 8259](https://www.rfc-editor.org/rfc/rfc8259) informed JSON syntax and the duplicate-key interoperability check.
- [JSON Schema object reference](https://json-schema.org/understanding-json-schema/reference/object) informed required fields and the decision to reject extra fields.
