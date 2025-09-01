# Q&A Validation & Accuracy Verification Guide

## Overview

The WHINT API Assistant now includes comprehensive Q&A logging and validation features to help you verify answer accuracy and track all interactions.

## 📁 File Structure

After running questions, you'll find these files in the `runs/` directory:

```
runs/
├── runs.jsonl              # Raw Q&A data (JSONL format)
├── qa_sessions.md          # Numbered Q&A sessions (human-readable)
├── answer_YYYYMMDDTHHMMSSZ.md  # Large answers (if >5000 chars)
└── ...
```

## 🔍 How to Verify Answer Accuracy

### 1. **In-App Validation**

Every answer now includes a **"Data Validation & Accuracy Check"** expander that shows:

#### For Asset-Based Answers:
- **Source file** being used
- **Total records** in the source
- **Filtered records** after applying your question
- **Sample data** (first 3 records) for verification
- **Data distribution** (top senders/receivers)
- **Accuracy verification tips**

#### For API-Based Answers:
- **API endpoint** used
- **Response items count**
- **Sample API response data**
- **Data distribution** by type
- **Accuracy verification tips**

#### For Cached Answers:
- **Cache timestamp**
- **Original response summary**
- **Verification tips** for cache relevance

### 2. **Sidebar Q&A History**

In the sidebar, you can:
- **View Q&A Sessions**: Click to see all numbered Q&A sessions
- **Check Total Sessions**: See how many Q&A sessions you've run
- **Quick Access**: Direct access to your question history

### 3. **Numbered Q&A File**

The `runs/qa_sessions.md` file contains:

```markdown
## Q&A #1

**Timestamp:** 20241220T143022Z
**Model:** google:gemini-2.0-flash
**Source:** assets

### Question
Show me SAP interfaces

### Answer
Found 120 SAP-related interfaces...

### Data Validation
- **Total records in source:** 194
- **Records after filtering:** 120
- **Filter applied:** question_based_filtering
- **Data source file:** flattened_interfaces_20250820_112523.json

---
```

## 🛠️ Using the Q&A Analyzer Tool

### Basic Analysis
```bash
python qa_analyzer.py
```
Shows:
- Session overview with timestamps and sources
- Data source analysis
- Model usage patterns
- Data validation summary
- Accuracy verification checklist

### View Specific Session
```bash
python qa_analyzer.py show 1
```
Shows detailed information for Q&A session #1

### Check Data Consistency
```bash
python qa_analyzer.py validate
```
Checks for:
- Same questions with different answers
- Data source consistency
- Potential inconsistencies

## ✅ Accuracy Verification Checklist

For each Q&A session, verify:

### 1. **Question Intent**
- [ ] Does the question clearly state what you want?
- [ ] Is the data source appropriate for your question?
- [ ] Does the filtering logic match your intent?

### 2. **Data Source Verification**
- [ ] Is the source file correct (flattened_interfaces vs all_data_sample)?
- [ ] Are the total record counts reasonable?
- [ ] Does the file timestamp match your expectations?

### 3. **Filtering Accuracy**
- [ ] Does the filtered count make sense?
- [ ] Are the sample records relevant to your question?
- [ ] Does the data distribution look correct?

### 4. **Response Quality**
- [ ] Does the answer directly address your question?
- [ ] Are the numbers and statistics accurate?
- [ ] Does the response match the underlying data?

### 5. **Cross-Validation**
- [ ] Compare with your knowledge of the system
- [ ] Check if similar questions give consistent answers
- [ ] Verify against other data sources if available

## 📊 Understanding the Data

### Asset-Based Responses
- **Source**: Local JSON files (flattened_interfaces_*.json)
- **Filtering**: Based on question keywords (SAP, MuleSoft, etc.)
- **Validation**: Check sample data and distribution counts

### API-Based Responses
- **Source**: Live WHINT API calls
- **Endpoint**: Varies based on query type (/sap, /mule, /interfaces)
- **Validation**: Check response structure and item counts

### Cached Responses
- **Source**: Previously cached API responses
- **Timestamp**: When the cache was created
- **Validation**: Verify cache is still relevant

## 🔧 Troubleshooting Accuracy Issues

### If Answers Seem Wrong:

1. **Check the Data Source**
   - Verify the correct file is being used
   - Check if data has been updated recently

2. **Review the Filtering**
   - Look at the sample data in the validation expander
   - Check if the filtering logic is appropriate

3. **Compare with Raw Data**
   - Use the sample data shown in validation
   - Check the data distribution counts

4. **Re-run with Different Wording**
   - Try rephrasing your question
   - Use more specific keywords

### Common Issues:

- **Wrong file**: Check if using flattened_interfaces vs all_data_sample
- **Over-filtering**: Question too specific, getting 0 results
- **Under-filtering**: Question too broad, getting too many results
- **Cache issues**: Using old cached data instead of fresh data

## 📈 Best Practices

1. **Start Specific**: Ask specific questions like "Show me SAP interfaces" rather than "Show me interfaces"

2. **Use Validation**: Always check the "Data Validation & Accuracy Check" expander

3. **Review History**: Use the Q&A analyzer to spot patterns and inconsistencies

4. **Cross-Reference**: Compare answers with your knowledge of the system

5. **Document Issues**: Note any accuracy problems for future reference

## 🎯 Example Validation Workflow

1. **Ask a question**: "Show me SAP interfaces"
2. **Check the answer**: Review the generated response
3. **Open validation**: Click "Data Validation & Accuracy Check"
4. **Verify source**: Confirm using flattened_interfaces file
5. **Check counts**: Total 194, filtered 120 (reasonable?)
6. **Review sample**: Look at first 3 records - are they SAP-related?
7. **Check distribution**: Top senders/receivers make sense?
8. **Save to history**: Q&A automatically saved to numbered file
9. **Analyze later**: Use `python qa_analyzer.py` to review patterns

This systematic approach ensures you can trust the accuracy of your Q&A sessions and quickly identify any issues.
