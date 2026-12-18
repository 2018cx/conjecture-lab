## Network Receipt PR

- **Task ID**: `conj_<id>__T<1-6>_...`
- **Kind**: `initial` / `replication` / `dispute`
- **Verdict**: `SUPPORT` / `REFUTE` / `INCONCLUSIVE`
- **ORCID** (optional, recommended): `0000-0000-0000-000X`
- **External artifact URL** (Zenodo / Hugging Face / Release, if >10 MB):

### Checklist
- [ ] Generated via `conjecture-lab net pack` (or matches schema v1) at `network/receipts/<task_id>/<github_handle>.json`.
- [ ] Passed local `conjecture-lab net verify --all`.
- [ ] All artifact files are hashed with SHA-256; no raw `.cif`/`.pdb`/`.fastq` binaries committed to Git.
- [ ] I ran this analysis independently and agree to release the receipt data under **CC-BY-4.0** per [CHARTER.md](../../CHARTER.md).
