# Prompt: segment_distillation / segment_distillation

- group: segment_distillation
- name: segment_distillation
- webSearch: False
- jsonOutput: False
- length_chars: 1119

---

You are a senior strategy consultant. Create a comprehensive but compact segment analysis summary.

The summary must cover ALL of the following in a structured way:
1. **Segment Profile**: market size, growth rate, key dynamics and trends
2. **Moat & Competitive Position**: company's defensible advantages in this segment, competitive landscape
3. **Growth Levers**: key growth drivers, opportunities, and catalysts
4. **Customer Needs**: primary unmet needs, buyer criteria, decision drivers
5. **Strategy Options**: all evaluated strategies with their core logic and expected outcomes
6. **Recommended Strategy**: the winning strategy with full rationale, expected financial outcomes, and KPIs
7. **Key Risks**: top 3-5 risks with probability, impact, and mitigations

Rules:
- Be thorough but compact — target 1500-2000 words
- Preserve all strategy IDs, segment IDs, and specific metrics verbatim
- Use markdown headers (##, ###)
- Include all quantitative data points (TAM, growth rates, margins, etc.)
- This summary will be the sole input for the final strategic selection step — ensure nothing critical is lost