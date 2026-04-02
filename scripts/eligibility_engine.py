import re
import json

class EligibilityEngine:
    def __init__(self):
        pass

    def extract_rules(self, scheme):
        """
        Parses raw eligibility text into structured rule boundaries.
        Returns a dictionary of extracted constraints.
        """
        rules = {
            "max_income": None,
            "min_age": None,
            "max_age": None,
            "gender": None,
            "category": [],
            "occupation": None,
        }
        
        # Combine eligibility, description and benefits to extract broad rules
        text_parts = scheme.get('eligibility', [])
        if isinstance(text_parts, str):
            text_parts = [text_parts]
            
        text = " ".join(text_parts).lower()
        desc = scheme.get('description', '').lower()
        full_text = text + " " + desc
        
        # 1. Income Extraction
        # Matches: "income not exceed 2 lakh", "income less than ₹ 200000", "income below Rs. 2,00,000"
        income_match = re.search(r'income.*?not exceed.*?₹?\s*([\d,]+)', text)
        if not income_match:
            income_match = re.search(r'income.*?(?:less than|below|up to|upto).*?(?:₹|rs\.?)\s*([\d,]+)', text)
        
        if income_match:
            val_str = income_match.group(1).replace(',', '')
            if val_str.isdigit():
                rules['max_income'] = int(val_str)
                
        # Matches "income limit is 8 lakh"
        lakh_match = re.search(r'income.*?(\d+(?:\.\d+)?)\s*lakh', text)
        if lakh_match:
            rules['max_income'] = int(float(lakh_match.group(1)) * 100000)

        # 2. Age Extraction
        # Matches: "between 18 and 35 years", "18 to 35 years", "18-35 years"
        age_range_match = re.search(r'(?:between|from|age).*?(\d{1,2})\s*(?:to|and|-)\s*(\d{1,2})\s*years?', text)
        if age_range_match:
            rules['min_age'] = int(age_range_match.group(1))
            rules['max_age'] = int(age_range_match.group(2))
        else:
            min_age_match = re.search(r'(?:above|minimum|at least).*?(\d{1,2})\s*years?', text)
            if min_age_match:
                rules['min_age'] = int(min_age_match.group(1))
                
            max_age_match = re.search(r'(?:below|maximum|not more than).*?(\d{1,2})\s*years?', text)
            if max_age_match:
                rules['max_age'] = int(max_age_match.group(1))

        # 3. Gender Extraction
        if re.search(r'\b(?:women|girl|female)\b', full_text):
            # If male/boy isn't mentioned, it's strictly for females
            if not re.search(r'\b(?:men|boy|male)\b', full_text):
                rules['gender'] = 'female'

        # 4. Category Extraction
        if re.search(r'\b(?:sc|scheduled caste)\b', full_text):
            rules['category'].append('SC')
        if re.search(r'\b(?:st|scheduled tribe)\b', full_text):
            rules['category'].append('ST')
        if re.search(r'\b(?:obc|backward class)\b', full_text):
            rules['category'].append('OBC')
        if re.search(r'\b(?:minority)\b', full_text):
            rules['category'].append('Minority')

        # 5. Occupation / Domain
        if re.search(r'\b(?:student|scholarship|degree|study|school|college|university)\b', full_text):
            rules['occupation'] = 'student'
        elif re.search(r'\b(?:entrepreneur|business|startup|industry|msme)\b', full_text):
            rules['occupation'] = 'business'
        elif re.search(r'\b(?:farmer|agriculture)\b', full_text):
            rules['occupation'] = 'farmer'

        return rules

    def check_eligibility(self, user_profile, scheme):
        """
        Matches a user profile against a scheme's extracted eligibility rules.
        Returns a dictionary with evaluation results.
        """
        rules = self.extract_rules(scheme)
        
        matched_rules = []
        failed_rules = []
        
        total_conditions = 0
        passed_conditions = 0
        
        # 1. Income Check
        if rules['max_income'] is not None and 'income' in user_profile:
            total_conditions += 1
            if user_profile['income'] <= rules['max_income']:
                passed_conditions += 1
                matched_rules.append(f"Income (₹{user_profile['income']}) is within limit of ₹{rules['max_income']}")
            else:
                failed_rules.append(f"Income (₹{user_profile['income']}) exceeds limit of ₹{rules['max_income']}")

        # 2. Age Check
        user_age = user_profile.get('age')
        if user_age:
            if rules['min_age'] is not None:
                total_conditions += 1
                if user_age >= rules['min_age']:
                    passed_conditions += 1
                    matched_rules.append(f"Age ({user_age}) is >= minimum {rules['min_age']}")
                else:
                    failed_rules.append(f"Age ({user_age}) is below minimum {rules['min_age']}")
                    
            if rules['max_age'] is not None:
                total_conditions += 1
                if user_age <= rules['max_age']:
                    passed_conditions += 1
                    matched_rules.append(f"Age ({user_age}) is <= maximum {rules['max_age']}")
                else:
                    failed_rules.append(f"Age ({user_age}) exceeds maximum {rules['max_age']}")

        # 3. Gender Check
        if rules['gender'] is not None and 'gender' in user_profile:
            total_conditions += 1
            if user_profile['gender'].lower() == rules['gender'].lower():
                passed_conditions += 1
                matched_rules.append(f"Gender matches requirement ({rules['gender'].capitalize()})")
            else:
                failed_rules.append(f"Scheme is specifically for {rules['gender'].capitalize()}s")

        # 4. Category Check
        if rules['category'] and 'category' in user_profile:
            total_conditions += 1
            user_cat = user_profile['category'].upper()
            # If user category is in the scheme's allowed categories, or if scheme is for all
            if user_cat in [c.upper() for c in rules['category']]:
                passed_conditions += 1
                matched_rules.append(f"Category '{user_cat}' is eligible")
            else:
                failed_rules.append(f"Scheme is targeted for categories: {', '.join(rules['category'])}")

        # 5. Occupation Check
        if rules['occupation'] is not None and 'occupation' in user_profile:
            # We don't strictly fail on occupation as it can be broad, but we reward matches
            if user_profile['occupation'].lower() == rules['occupation'].lower():
                total_conditions += 1
                passed_conditions += 1
                matched_rules.append(f"Profile matches intended occupation ({rules['occupation']})")

        # Calculate Score
        if total_conditions == 0:
            # If no strict rules were extracted, we assume 100% eligibility based on FAISS semantic match
            score = 100
            eligible = True
        else:
            score = int((passed_conditions / total_conditions) * 100)
            eligible = len(failed_rules) == 0
            
        if eligible:
            reason = "You appear fully eligible based on extracted rules."
        else:
            reason = f"You miss {len(failed_rules)} requirement(s)."
                
        return {
            "scheme_name": scheme.get("scheme_name", "Unknown"),
            "eligible": eligible,
            "score": score,
            "reason": reason,
            "matched_rules": matched_rules,
            "failed_rules": failed_rules,
            "scheme_data": scheme
        }

    def filter_and_rank(self, user_profile, schemes):
        """
        Takes a list of schemes (e.g., from FAISS), evaluates them against the profile,
        and sorts them by eligibility score (descending).
        """
        results = []
        for scheme in schemes:
            eval_result = self.check_eligibility(user_profile, scheme)
            results.append(eval_result)
            
        # Sort: First by eligible (True > False), then by score (High > Low)
        results.sort(key=lambda x: (x['eligible'], x['score']), reverse=True)
        return results

def run_tests():
    print("🧪 Running Eligibility Engine Tests...")
    engine = EligibilityEngine()
    
    # Mock Schemes
    student_scheme = {
        "scheme_name": "Post Matric Scholarship for SC Students",
        "description": "Financial assistance for SC students.",
        "eligibility": [
            "Must be a student.",
            "Must belong to SC category.",
            "Family income should not exceed ₹ 2,50,000 per annum."
        ]
    }
    
    business_scheme = {
        "scheme_name": "Women Entrepreneurship Loan",
        "description": "Funding for women-led startups.",
        "eligibility": [
            "Must be women entrepreneur.",
            "Age between 18 and 45 years."
        ]
    }
    
    # Test Profiles
    student_profile = {
        "age": 21,
        "gender": "male",
        "category": "SC",
        "income": 150000,
        "occupation": "student"
    }
    
    women_biz_profile = {
        "age": 30,
        "gender": "female",
        "category": "General",
        "income": 500000,
        "occupation": "business"
    }
    
    print("\n--- Test 1: Student Profile on Student Scheme ---")
    res1 = engine.check_eligibility(student_profile, student_scheme)
    print(json.dumps(res1, indent=2, default=str))
    assert res1['eligible'] == True
    
    print("\n--- Test 2: Student Profile on Women Biz Scheme ---")
    res2 = engine.check_eligibility(student_profile, business_scheme)
    print(json.dumps(res2, indent=2, default=str))
    assert res2['eligible'] == False
    assert any("Female" in rule for rule in res2['failed_rules'])
    
    print("\n--- Test 3: Women Biz Profile on Women Biz Scheme ---")
    res3 = engine.check_eligibility(women_biz_profile, business_scheme)
    print(json.dumps(res3, indent=2, default=str))
    assert res3['eligible'] == True

if __name__ == "__main__":
    run_tests()
