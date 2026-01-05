<!--
  ============================================================================
  SYNC IMPACT REPORT
  ============================================================================
  Version change: 1.0.0 → 1.1.0 (MINOR - new principle added)
  
  Modified principles: None
  
  Added sections:
    - Principle 5: Documentation Language (Traditional Chinese requirement)
  
  Removed sections: None
  
  Templates requiring updates:
    ✅ plan-template.md - Constitution Check section updated with language gate
    ✅ spec-template.md - Requirements align with principles
    ✅ tasks-template.md - Task phases align with quality gates
  
  Follow-up TODOs: None
  ============================================================================
-->

# Project Constitution: wt

**Version**: 1.1.0  
**Ratification Date**: 2026-01-05  
**Last Amended**: 2026-01-05

## Preamble

This constitution defines the non-negotiable principles governing the development of
the **wt** project. All feature specifications, implementation plans, and code
contributions MUST comply with these principles. Violations require explicit
justification and governance review before proceeding.

---

## Principle 1: Code Quality

All code contributions MUST maintain high standards of readability, maintainability,
and correctness.

### Requirements

- All Python code MUST pass `ruff` linting with zero errors before merge.
- All Python code MUST be formatted with `ruff format` or an equivalent formatter.
- All functions and classes MUST include docstrings describing purpose, parameters,
  and return values.
- Type hints MUST be used for all function signatures and class attributes.
- Code complexity MUST be minimized: functions SHOULD NOT exceed 50 lines; cyclomatic
  complexity SHOULD NOT exceed 10 per function.
- Magic numbers and hardcoded strings MUST be replaced with named constants or
  configuration values.
- Dead code, unused imports, and commented-out code MUST be removed before merge.

### Rationale

Consistent code quality reduces cognitive load during reviews, accelerates onboarding
of new contributors, and prevents accumulation of technical debt that slows future
development.

---

## Principle 2: Testing Standards

All features MUST be verified through automated tests that provide confidence in
correctness and prevent regressions.

### Requirements

- All new features MUST include unit tests covering core logic paths.
- Integration tests MUST be written for any feature involving external dependencies
  (databases, APIs, file systems).
- Test coverage for new code MUST be at least 80% of statements.
- Tests MUST be deterministic: no flaky tests are permitted in the main branch.
- Tests MUST run in isolation without requiring manual setup or external services
  (use mocks, fixtures, or containers).
- Test names MUST clearly describe the scenario being tested using the pattern:
  `test_<function>_<scenario>_<expected_outcome>`.
- All tests MUST pass before any code is merged to the main branch.

### Rationale

Comprehensive testing catches bugs early, enables confident refactoring, and serves
as living documentation of expected behavior. Flaky tests erode trust and waste
developer time.

---

## Principle 3: User Experience Consistency

All user-facing interfaces MUST provide a predictable, intuitive, and coherent
experience.

### Requirements

- CLI commands MUST follow consistent naming conventions (verb-noun pattern, e.g.,
  `create-project`, `list-tasks`).
- All CLI commands MUST provide `--help` documentation with usage examples.
- Error messages MUST be actionable: they MUST explain what went wrong and suggest
  how to fix it.
- Output formats MUST be consistent across commands (e.g., consistent use of colors,
  spacing, and structure).
- Interactive prompts MUST have sensible defaults and support non-interactive mode
  via flags.
- Breaking changes to CLI interfaces MUST be documented in release notes and follow
  semantic versioning.
- User-facing text MUST be free of jargon, typos, and grammatical errors.

### Rationale

Consistent UX reduces user friction, lowers the learning curve, and builds trust.
Inconsistent interfaces frustrate users and increase support burden.

---

## Principle 4: Performance Requirements

All features MUST meet defined performance thresholds and avoid introducing
regressions.

### Requirements

- CLI commands MUST respond within 500ms for operations not involving network or
  heavy I/O.
- Memory usage MUST remain under 100MB for typical workloads unless explicitly
  justified.
- Long-running operations MUST display progress indicators to the user.
- Performance-critical paths MUST be profiled before and after significant changes.
- No O(n²) or worse algorithms are permitted for operations on user-scale data
  (>1000 items) without explicit justification and approval.
- Startup time MUST remain under 200ms for the main entry point.
- Resource cleanup (file handles, connections) MUST be guaranteed via context
  managers or equivalent patterns.

### Rationale

Poor performance degrades user experience, limits adoption, and can indicate deeper
architectural problems. Proactive measurement prevents gradual degradation.

---

## Principle 5: Documentation Language

All project documentation MUST be written in Traditional Chinese (zh-TW) to ensure
consistency and accessibility for the target audience.

### Requirements

- All feature specifications (`spec.md`) MUST be written in Traditional Chinese.
- All implementation plans (`plan.md`) MUST be written in Traditional Chinese.
- All user-facing documentation (README, guides, help text) MUST be written in
  Traditional Chinese.
- Error messages and CLI output displayed to users MUST be in Traditional Chinese.
- Code comments MAY be written in English for technical clarity, but inline
  documentation intended for end users MUST be in Traditional Chinese.
- Technical terms without established Traditional Chinese equivalents MAY retain
  their English form with parenthetical explanation on first use.
- All documentation MUST use proper Traditional Chinese punctuation (e.g., 「」for
  quotations, 、for enumeration).

### Rationale

Consistent language usage ensures accessibility for the primary user base, reduces
communication friction, and maintains professional quality across all project
artifacts.

---

## Governance

### Amendment Procedure

1. Propose changes via a pull request modifying this constitution file.
2. Changes MUST include a rationale explaining the need for the amendment.
3. Version number MUST be incremented according to semantic versioning:
   - **MAJOR**: Removal or fundamental redefinition of a principle.
   - **MINOR**: Addition of new principles or material expansion of guidance.
   - **PATCH**: Clarifications, wording improvements, or typo fixes.
4. All active maintainers MUST be notified of proposed amendments.
5. Amendments take effect upon merge to the main branch.

### Compliance Review

- All feature specifications MUST include a "Constitution Check" section verifying
  alignment with each principle.
- Implementation plans MUST document how each principle will be satisfied.
- Code reviews MUST verify compliance with applicable principles.
- Violations discovered post-merge MUST be addressed in the next release cycle.

### Versioning Policy

This constitution follows semantic versioning. The version number reflects the
governance impact of changes:

| Change Type | Version Bump | Example |
|-------------|--------------|---------|
| Principle removed or redefined | MAJOR | 1.0.0 → 2.0.0 |
| New principle added | MINOR | 1.0.0 → 1.1.0 |
| Wording clarification | PATCH | 1.0.0 → 1.0.1 |

---

## Appendix: Constitution Check Template

Use this checklist in feature specifications and implementation plans:

```markdown
## Constitution Check

- [ ] **Code Quality**: Linting, formatting, type hints, docstrings planned
- [ ] **Testing Standards**: Test strategy defined, coverage target identified
- [ ] **UX Consistency**: CLI conventions followed, error messages actionable
- [ ] **Performance**: Thresholds identified, profiling planned if applicable
- [ ] **Documentation Language**: All specs, plans, and user docs in Traditional Chinese (zh-TW)
```
