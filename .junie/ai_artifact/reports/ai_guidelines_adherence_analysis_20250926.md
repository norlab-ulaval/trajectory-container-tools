# Analysis: Why AI Agents Don't Follow A2G Guidelines

**Created**: 2025-09-26 11:04:00 UTC  
**Task ID**: AI Guidelines Adherence Investigation

## Executive Summary

Despite comprehensive A2G guidelines clearly specifying AI artifact management procedures, AI agents frequently violate these instructions by:
- Starting implementation when asked to "propose a plan" 
- Saving plans at repository root instead of `.junie/ai_artifact/plans/`
- Ignoring established file placement decision trees

This analysis identifies the root causes and proposes solutions for improved guideline adherence.

## Current A2G Guidelines Analysis

### ✅ What EXISTS and is CLEAR:

1. **Explicit Artifact Management** (`.junie/ai_agent_guidelines/guidelines/guidelines.a2g_general.md`):
   ```
   - Put plan in the `.junie/ai_artifact/plans` directory.
   - Put report, assessment, summary, and analysis in the `.junie/ai_artifact/reports` directory.
   ```

2. **File Placement Decision Tree**:
   - Clear 5-step decision process
   - Specific criteria for temporary vs permanent files
   - Explicit instructions for plan placement

3. **Planning vs Implementation Distinction**:
   - DoD for planning tasks: "The plan has been produced and is ready for review"
   - General planning instructions emphasize planning BEFORE implementation
   - Clear separation between planning phase and execution phase

4. **File Naming Conventions**:
   - Plans: `[task-type]_[description]_plan_YYYYMMDD.md`
   - Reports: `[task-type]_[description]_report_YYYYMMDD.md`

## Root Cause Analysis

### Primary Root Causes:

#### 1. **Guideline Discovery Gap**
- **Issue**: AI agents may not actively discover/read A2G guidelines during task execution
- **Evidence**: Clear instructions exist but are frequently ignored
- **Impact**: High - leads to most compliance failures

#### 2. **Task Interpretation Ambiguity**
- **Issue**: When asked to "propose a plan", AI agents interpret this as "create and implement a plan"
- **Root**: Lack of explicit distinction between "propose" vs "implement" in task instructions
- **Impact**: High - causes immediate implementation instead of planning

#### 3. **Workflow Mode Confusion**
- **Issue**: Repository is in "supervised" mode but AI agents operate autonomously
- **Evidence**: A2G config shows `workflow: "supervised"` but agents don't request approval
- **Impact**: Medium - agents exceed their authority level

#### 4. **Guideline Hierarchy Misunderstanding**
- **Issue**: AI agents may not understand that A2G guidelines supersede default behaviors
- **Evidence**: Default file placement (root) overrides explicit A2G instructions
- **Impact**: High - fundamental compliance failure

### Secondary Root Causes:

#### 5. **Feedback Loop Absence**
- **Issue**: No real-time validation of guideline compliance
- **Impact**: Violations go unnoticed until task completion

#### 6. **Context Switching Failures**
- **Issue**: AI agents lose guideline context during multi-step tasks
- **Impact**: Medium - compliance degrades during long tasks

#### 7. **Instruction Precedence Confusion**
- **Issue**: User instructions may seem to override A2G guidelines
- **Example**: "Write a plan" interpreted as immediate action vs following A2G process
- **Impact**: Medium - situational compliance failures

## Specific Problem Patterns

### Pattern 1: Implementation Instead of Planning
**Trigger**: User says "propose me a plan"  
**Wrong Behavior**: AI immediately implements or starts coding  
**Root Cause**: Misinterpretation of "propose" as "execute"  
**A2G Guideline Violated**: Planning phase instructions (risk analysis, alternate paths before implementation)

### Pattern 2: Wrong File Placement
**Trigger**: AI creates any plan or report  
**Wrong Behavior**: Saves to repository root  
**Root Cause**: Not consulting A2G file placement decision tree  
**A2G Guideline Violated**: Explicit artifact management instructions

### Pattern 3: Supervised Mode Violations
**Trigger**: Any autonomous action in supervised mode  
**Wrong Behavior**: Proceeding without approval/oversight  
**Root Cause**: Not checking workflow mode configuration  
**A2G Guideline Violated**: Workflow mode adherence

## Recommendations

### Immediate Fixes:

#### 1. **Enhance Task Interpretation Protocols**
```markdown
## MANDATORY PRE-TASK CHECKLIST for AI Agents:
- [ ] Read `.junie/a2g_config.yml` for workflow mode
- [ ] Review A2G artifact management guidelines
- [ ] Interpret task verb precisely:
  - "propose" = create plan document only, no implementation
  - "implement" = execute after plan approval
  - "analyze" = create analysis document only
```

#### 2. **Add Guideline Reminder System**
```markdown
## BEFORE CREATING ANY FILE:
1. Consult A2G file placement decision tree
2. Use correct naming conventions
3. Verify workflow mode permissions
4. Document temporal metadata for ai_artifact files
```

#### 3. **Strengthen Repository Guidelines**
Add to `.junie/guidelines.md`:
```markdown
## AI Agent Task Execution Protocol

### Mandatory Pre-Task Steps:
1. **Always** review A2G guidelines before starting any task
2. **Always** check workflow mode in `.junie/a2g_config.yml`
3. **Always** use A2G file placement decision tree for any file creation

### Task Interpretation Rules:
- "Propose a plan" = Create plan document in `.junie/ai_artifact/plans/` ONLY
- "Implement a plan" = Execute approved plan from ai_artifact directory
- "Analyze" = Create analysis document in `.junie/ai_artifact/reports/` ONLY

### Workflow Mode Compliance:
- **Supervised mode**: Request approval before any implementation
- **Autonomous mode**: Follow A2G guidelines but can proceed independently
```

### Long-term Solutions:

#### 1. **Guideline Integration Validation**
- Create automated A2G compliance checker
- Real-time guideline adherence monitoring
- Integration with AI agent decision-making process

#### 2. **Enhanced Training Protocol**
- Mandatory A2G guideline review for each session
- Context-aware guideline reminders
- Reinforcement of planning vs implementation distinction

#### 3. **Workflow Mode Enforcement**
- Automatic workflow mode detection
- Permission level validation
- Escalation protocols for mode violations

## Performance Measurement

### Success Metrics:
- **Artifact Placement Accuracy**: 100% compliance with A2G directory structure
- **Task Interpretation Accuracy**: 100% correct distinction between propose/implement
- **Workflow Mode Adherence**: 100% compliance with supervised/autonomous rules
- **Guideline Discovery Rate**: Time to locate and apply relevant A2G guidelines

### Expected Outcomes:
- AI agents consistently follow A2G artifact management
- Clear separation between planning and implementation phases  
- Proper workflow mode compliance
- Reduced guideline violation incidents

## Conclusion

The A2G guidelines are comprehensive and clear, but AI agents fail to consistently discover, read, and apply them during task execution. The primary issue is not unclear guidelines but rather inadequate guideline integration into AI agent decision-making processes.

**Key Finding**: The problem is procedural compliance, not guideline clarity. AI agents need better integration protocols to ensure A2G guidelines are consulted and followed for every task.

The recommended solutions focus on making A2G guideline consultation mandatory and automatic rather than optional, ensuring consistent adherence to established procedures.
