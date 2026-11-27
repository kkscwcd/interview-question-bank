---
title: Caching & Performance
order: 5
---

## What is automatic dirty checking?

<!-- source: Hibernate.docx -->

Automatic dirty checking is a feature that saves us the effort of explicitly asking Hibernate to update the database when we modify the state of an object inside a transaction.

## Explain about the dirty checking feature of Hibernate?

<!-- source: Hibernate.docx -->

Dirty checking feature of the Hibernate allows users or developers to avoid time consuming data base write actions. This feature makes necessary updations and changes to the fields which require a change, remaining fields are left unchanged or untouched.
