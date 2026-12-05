import pandas as pd


def check_error_return_html_table(df, list_cols):
    tuple_df_error = get_selected_columns(df = df, list_cols=list_cols)

    if tuple_df_error[1] is not None:
        return tuple_df_error

    return (get_html_table(tuple_df_error[0]), None)

def get_html_table(df: pd.DataFrame):

    table_df = df.to_html(index = False, classes="table")

    return table_df
    
def get_selected_columns(df: pd.DataFrame, list_cols: list[str] = []):

    if len(list_cols) > 20:
        error = "Выбери до 20 столбцов включительно"
        new_df_with_ten_rows_cols = None

    else:
        new_df_with_ten_rows_cols = df[list_cols].iloc[:10]
        error = None

    return (new_df_with_ten_rows_cols, error)
