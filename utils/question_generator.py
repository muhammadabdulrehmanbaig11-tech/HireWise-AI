"""
Interview Question Generator
Generates interview questions based on matched skills, missing skills, and projects.
Can optionally use OpenAI if OPENAI_API_KEY is available.
"""

import os
from typing import List, Dict
try:
    import openai
except ImportError:
    openai = None

class InterviewQuestionGenerator:
    def __init__(self):
        self.api_key = os.getenv("OPENAI_API_KEY")
        if openai and self.api_key:
            openai.api_key = self.api_key
            
        self.general_tech = [
            "Can you explain a complex technical concept you recently learned?",
            "How do you ensure code quality and maintainability in your projects?",
            "Describe a time when you had to optimize performance. What approach did you take?",
            "How do you stay updated with the latest technologies?",
            "Explain the architecture of the most complex system you've built."
        ]
        
        self.behavioral = [
            "Tell me about a time you had a conflict with a team member. How did you resolve it?",
            "Describe a situation where you had to meet a tight deadline. How did you manage your time?",
            "Give an example of a time you failed. What did you learn from it?"
        ]

    def _generate_rule_based(self, matched_skills: List[str], missing_skills: List[str], projects: List[str]) -> Dict[str, List[str]]:
        questions = {
            "Technical": [],
            "Behavioral": self.behavioral.copy()[:3],
            "Skill-Gap": [],
            "Project": []
        }

        # Technical: exactly 5 questions.
        for skill in matched_skills[:5]:
            questions["Technical"].append(
                f"Can you describe your experience with {skill.title()} and how you've applied it?"
            )
        while len(questions["Technical"]) < 5:
            questions["Technical"].append(self.general_tech[len(questions["Technical"]) % len(self.general_tech)])

        # Skill-gap: exactly 3 questions.
        for skill in missing_skills[:3]:
            questions["Skill-Gap"].append(
                f"We noticed {skill.title()} is not strongly visible in your CV. How would you approach learning or proving this skill quickly?"
            )
        generic_gap = [
            "What is one technical area you are currently improving, and how are you measuring progress?",
            "How do you approach learning a completely new tool or framework for a project?",
            "Describe a time when you had to learn a technology on the job under time pressure."
        ]
        while len(questions["Skill-Gap"]) < 3:
            questions["Skill-Gap"].append(generic_gap[len(questions["Skill-Gap"]) % len(generic_gap)])

        # Project: exactly 2 questions.
        for proj in projects[:2]:
            questions["Project"].append(
                f"Could you walk us through your role, decisions, and challenges in '{proj}'?"
            )
        generic_projects = [
            "Tell me about a project you are most proud of and the measurable result you achieved.",
            "Describe a project that did not go as planned and how you handled the issue."
        ]
        while len(questions["Project"]) < 2:
            questions["Project"].append(generic_projects[len(questions["Project"]) % len(generic_projects)])

        # Ensure exactly the requested counts.
        questions["Technical"] = questions["Technical"][:5]
        questions["Behavioral"] = questions["Behavioral"][:3]
        questions["Skill-Gap"] = questions["Skill-Gap"][:3]
        questions["Project"] = questions["Project"][:2]
        return questions

    def _generate_llm(self, matched_skills: List[str], missing_skills: List[str], projects: List[str]) -> Dict[str, List[str]]:
        try:
            prompt = f"""
            Generate interview questions for a candidate.
            Matched skills: {', '.join(matched_skills)}
            Missing skills: {', '.join(missing_skills)}
            Projects: {', '.join(projects)}
            
            Provide exactly:
            - 5 Technical questions
            - 3 Behavioral questions
            - 3 Skill-Gap questions
            - 2 Project-based questions
            
            Format as plain text separated by categories:
            Technical:
            1. ...
            Behavioral:
            1. ...
            Skill-Gap:
            1. ...
            Project:
            1. ...
            """
            
            response = openai.ChatCompletion.create(
                model="gpt-3.5-turbo",
                messages=[{"role": "user", "content": prompt}],
                temperature=0.7,
                max_tokens=500
            )
            text = response.choices[0].message.content.strip()
            
            # Simple parser
            sections = {"Technical": [], "Behavioral": [], "Skill-Gap": [], "Project": []}
            current_section = None
            for line in text.split('\n'):
                line = line.strip()
                if not line: continue
                if "Technical:" in line: current_section = "Technical"
                elif "Behavioral:" in line: current_section = "Behavioral"
                elif "Skill-Gap:" in line: current_section = "Skill-Gap"
                elif "Project:" in line: current_section = "Project"
                elif current_section and line[0].isdigit():
                    # remove number "1. "
                    q = line.split('.', 1)[-1].strip()
                    sections[current_section].append(q)
            
            # Fallback if parsing fails
            if sum(len(v) for v in sections.values()) < 5:
                return self._generate_rule_based(matched_skills, missing_skills, projects)
                
            return sections
            
        except Exception as e:
            print(f"LLM generation failed: {e}. Falling back to rule-based.")
            return self._generate_rule_based(matched_skills, missing_skills, projects)

    def generate(self, matched_skills: List[str], missing_skills: List[str], projects: List[str]) -> Dict[str, List[str]]:
        if openai and self.api_key:
            return self._generate_llm(matched_skills, missing_skills, projects)
        else:
            return self._generate_rule_based(matched_skills, missing_skills, projects)
