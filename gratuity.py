


import pandas as pd
import matplotlib.pyplot as plt
#assumptions
valuation_date = pd.to_datetime("2026-12-31", dayfirst="True")
salary_growth = 0.05
discount_interest_rate = 0.04
turnover = 0.2
retirement_age = 60
## AS PER UAE LAWS
# Daily wage divisor = 30
# Days per year for first 5 yrs = 21
# Days per year after 5th year = 30
# Minimum Number of years to earn gratuity = 1
# Gratuity CAP (in months) = 24 months
def level2_gratuity(basic_salary, years):
    total = 0
    if years<1:
        return 0
    elif years<5:
        return basic_salary/30*21*years
    else:
        total = basic_salary/30*21*5+basic_salary*(years-5)
    if(total>basic_salary*24):
        return basic_salary*24
    else:
        return total

def level3_gratuity(basic_salary_today,age, years_of_service_today, salary_growth_rate, interest_rate, turnover_rate, number_of_years_to_project):
    total = 0
    dbo = 0
    service_today = years_of_service_today
    for i in range(1, int(number_of_years_to_project+1)):
        fraction_earned = service_today/(years_of_service_today+1)
        PV_gratuity = 0
        if age+i==retirement_age:
            
            PV_gratuity = level2_gratuity(basic_salary_today*(1+salary_growth_rate), years_of_service_today+1)/((1+interest_rate)**i)*((1-turnover_rate)**(i-1))
            total += PV_gratuity
            dbo += PV_gratuity*fraction_earned
            break;
        else:
            basic_salary_today = basic_salary_today*(1+salary_growth_rate)
            years_of_service_today = years_of_service_today+1
            PV_gratuity += level2_gratuity(basic_salary_today, years_of_service_today)/((1+interest_rate)**i)
            prob_of_leaving = ((1-turnover_rate)**(i-1))*turnover_rate#geometric dist
            PV_gratuity *= prob_of_leaving
            total += PV_gratuity
            dbo+=PV_gratuity*fraction_earned
            
       
    return [round(total,2),round(dbo,2)]



data = pd.read_csv("employees.csv")
data['Age'] = pd.to_datetime(data['date_of_birth'], dayfirst=True).apply(lambda x: valuation_date.year - x.year - ((valuation_date.month, valuation_date.day) < (x.month, x.day)))
data['Years_of_Service'] = (valuation_date - pd.to_datetime(data['date_of_joining'], dayfirst=True)).dt.days / 365.25
data['Walkaway_Gratuity'] = data.apply(lambda x: level2_gratuity(x['basic_salary'], x['Years_of_Service']), axis=1)

data[['EPV', 'DBO']] = data.apply(lambda x: level3_gratuity(x['basic_salary'],x['Age'],x['Years_of_Service'],salary_growth,discount_interest_rate,turnover,retirement_age-x['Age']), axis =1, result_type='expand')
data['epv_walkaway_ratio'] = data['EPV']/data['Walkaway_Gratuity']
dbodata = (data.groupby('department')['DBO'].sum().sort_values(ascending=False))
dbodata.plot(kind='bar', color='lightblue', rot=0)


plt.title('DBO per department')
plt.xlabel('Department')
plt.ylabel('Defined Benefit Obligation (in AED)')
plt.ticklabel_format(style='plain', axis='y')
plt.tight_layout()
plt.savefig('EOSB.png')
plt.show()
data.to_csv("EOSB_results.csv")
####TIME TO INCLUDE ACCOUNTING STANDARD IAS 19

#fraction earned = num of years service today/num of years service at exit
#imoportant Key full forms: DBO = DEFINED BENEFIT OBLIGATION, EOSB = End of service benefits (AKA GRATUITY)

#level 1 code, learning the concept
"""
Level 1 Gratuity Calculation - learning the concept
def level1_gratuity(basic_salary, years):
    total = 0
    if years<1:
        return 0
    elif years<5:
        return basic_salary/30*21*years
    else:
        total = basic_salary/30*21*5+basic_salary*(years-5)
    if(total>basic_salary*24):
        return basic_salary*24
    else:
        return total

print(level1_gratuity(8000, 10/12))
print(level1_gratuity(10000, 30))
"""
#level2 - calculating the walkaway liability

"""

employee_data = {
    "Name": ["Sara", "Ahmed", "Layla"],
    "Basic Salary": [9000, 6000, 8000],
    "years": [3, 7, 0.8]
}

def level2_gratuity(basic_salary, years):
    total = 0
    if years<1:
        return 0
    elif years<5:
        return basic_salary/30*21*years
    else:
        total = basic_salary/30*21*5+basic_salary*(years-5)
    if(total>basic_salary*24):
        return basic_salary*24
    else:
        return total
    
sum = 0
for i in range(len(employee_data)):
    
    sum+= level2_gratuity(employee_data["Basic Salary"][i], employee_data["years"][i])
print("Total Gratuity for all employees: ", sum)

"""

