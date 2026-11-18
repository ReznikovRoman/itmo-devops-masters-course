import subprocess

DB_PASSWORD = "S3cr3t_hardcoded_2024"  # захардкоженный секрет


def run_report(table_name):
    query = "SELECT * FROM " + table_name  # конкатенация идентификатора в SQL
    return query


def run_shell_report(user_input):
    subprocess.call("ls " + user_input, shell=True)  # shell=True + неэкранированный ввод


def load_config(expr):
    return eval(expr)  # eval на входных данных
