// Made-up findings, so the report screen can be built and checked without
// calling the backend or using any Gemini quota. The shape is exactly what
// POST /api/review returns. The "skipped" entry is here on purpose, to show
// the notice for parts of a file that could not be reviewed.
export const SAMPLE_SOURCE = "Sample report with made-up findings";

export const sampleReport = {
  findings: [
    {
      card_id: "command-injection",
      name: "OS Command Injection",
      severity: "Critical",
      line_number: 14,
      line_text: "    os.system('nslookup ' + domain)",
      explanation:
        "The domain value comes from the visitor and is added straight into a shell command, so a visitor can append extra commands that the server will run.",
      fix: "Pass the command to subprocess.run as a list without shell=True, and check the domain against an allowed pattern first.",
      cwe_id: "CWE-78",
      owasp: "A05:2025 Injection",
    },
    {
      card_id: "sql-injection",
      name: "SQL Injection",
      severity: "High",
      line_number: 27,
      line_text: "    cur.execute(\"SELECT * FROM users WHERE name = '\" + name + \"'\")",
      explanation:
        "The name is glued into the SQL text, so a visitor can type SQL of their own and read or change data in the database.",
      fix: "Use a parameterized query: cur.execute(\"SELECT * FROM users WHERE name = ?\", (name,)).",
      cwe_id: "CWE-89",
      owasp: "A05:2025 Injection",
    },
    {
      card_id: "hardcoded-secrets",
      name: "Hard-coded Credentials",
      severity: "High",
      line_number: 3,
      line_text: "API_SECRET = 'example-secret-value'",
      explanation:
        "A secret is written directly in the source file, so anyone who can read the code, including everyone with access to the repository, can use it.",
      fix: "Read the secret from an environment variable, for example os.environ[\"API_SECRET\"], and keep the value out of version control.",
      cwe_id: "CWE-798",
      owasp: "A07:2025 Authentication Failures",
    },
  ],
  summary: { Critical: 1, High: 2, Medium: 0, Low: 0 },
  skipped: [{ start_line: 60, end_line: 88 }],
};
