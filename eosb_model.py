import pandas as pd
import matplotlib.pyplot as plt
retirement_age = 60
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
    service_cost = 0
    for i in range(1, int(number_of_years_to_project+1)):
        fraction_earned = service_today/(years_of_service_today+1)
        PV_gratuity = 0
        if age+i==retirement_age:
            
            PV_gratuity = level2_gratuity(basic_salary_today*(1+salary_growth_rate), years_of_service_today+1)/((1+interest_rate)**i)*((1-turnover_rate)**(i-1))
            total += PV_gratuity
            dbo += PV_gratuity*fraction_earned
            service_cost += PV_gratuity*(1/(years_of_service_today+1))
            break;
        else:
            basic_salary_today = basic_salary_today*(1+salary_growth_rate)
            years_of_service_today = years_of_service_today+1
            PV_gratuity += level2_gratuity(basic_salary_today, years_of_service_today)/((1+interest_rate)**i)
            prob_of_leaving = ((1-turnover_rate)**(i-1))*turnover_rate#geometric dist
            PV_gratuity *= prob_of_leaving
            total += PV_gratuity
            dbo+=PV_gratuity*fraction_earned
            service_cost += PV_gratuity*(1/(years_of_service_today))
       
    return [round(total,2),round(dbo,2), round(service_cost,2)]

def expected_payout_next_year(basic,age,years,salary_growth,turnover):
    if(age+1==60):
        return level2_gratuity(basic*(1+salary_growth),years+1)
    else:
        return level2_gratuity(basic*(1+salary_growth),years+1)*turnover
