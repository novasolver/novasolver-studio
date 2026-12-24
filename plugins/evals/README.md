# Does Claude load the right skill?

Cases for `claude plugin eval`. They only measure which skill is loaded, so no solver runs. They live outside the plugin folder to keep the published plugin small. To run them, copy the plugin to a scratch folder, copy `novasolver-fea/` into it as `evals/`, and run there:

```sh
claude plugin eval . --ablation none --runs 3 --no-publish --trust-plugin
```
