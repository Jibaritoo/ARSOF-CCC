# Company OPORD Generator

The project is an AI assistant that generates a company-level operations order after a user
uploads a battalion operations order.

The assistant uses military doctrine and the uploaded battalion order as its source
material. The design includes specialized agents for task organization, general situation,
threat assessment, the friendly plan (blue plan/COA), warning order production, MTOE/
schoolhouse rubric compliance, and final assembly. See `resources/architecture/agent-design.md`
for the full pipeline and how the agents depend on each other.

**Current status:** Task Organization is built and tested — see `bn_taskorg_generator/`, a
sibling folder to this one. Every other agent is specified here but not yet implemented.

This repository is the specification for the tool as a whole. Application code for Task
Organization lives in `bn_taskorg_generator/`; code for the other six agents doesn't exist
yet. The specs live in `resources/`, split into constraints (goals and non-goals),
requirements (user stories, acceptance criteria, formal EARS obligations, auth, data model,
API contracts), and architecture (agent design, ADRs). Read the one file that answers your
question rather than the whole folder — `CLAUDE.md` has the routing guide.
