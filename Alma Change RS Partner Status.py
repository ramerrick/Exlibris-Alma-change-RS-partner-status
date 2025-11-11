#Setting variables that will be used to build eResource API urls
#partner_key = os.getenv('sandbox_rachel_testing_key') #Alma sandbox API key (Rachel's testing key)
partner_key = os.getenv('partners_key')#Alma production API key
get_headers = {'Accept': 'application/json'}
put_headers = CaseInsensitiveDict() #Used to send JSON portfolio object.
put_headers["Content-Type"] = "application/json" #Used to send JSON portfolio object.

df = pd.read_excel('RS partners LADD status active.xlsx', sheet_name='Sheet1')
partner_array = df['Partner Code'].tolist()

response_df_data = {'Partner Code' : partner_array}
response_df = pd.DataFrame(response_df_data, columns=['Partner Code' , 'Notes'] )

#Variables used to detect and report errors.
url_error = '<errorsExist>true</errorsExist>' #Test to indicate when an error is pressent in API request url.
error_message = '<errorMessage>(.+)</errorMessage>' #Extracting the error message from API response.
data_object_error = '"errorsExist":true' #Test to indicate when an error is pressent in JSON data object.

for i in range(len(partner_array)):
    partner = str(partner_array[i])
    #Building URL wil variables and electronic resource API key.
    url = ('https://api-aps.hosted.exlibrisgroup.com/almaws/v1/partners/' + partner + '?apikey='+ partner_key)
    get_response = req.get(url, headers=get_headers)
    get_data = str(get_response.text)
    data = json.loads(get_data)
    data['partner_details']['status'] = 'INACTIVE'
    updated_json_str = json.dumps(data, ensure_ascii=False)
    partner_response = req.put(url, headers=put_headers, data=updated_json_str.encode('utf-8'))
    
    #Selection statement if there is an error add error message to notes column of data frame, else No errors detected.
    #Testing for API url error, if error pressent add error to notes column.
    if url_error in partner_response.text:
        note = re.search(error_message, partner_response.text)
        response_df.at[i, 'Notes'] = note.group(1)
    
    #Testing for data object error, if error pressent add error to notes column.
    elif data_object_error in partner_response.text:
        note = partner_response.text
        response_df.at[i, 'Notes'] = note
    
    #Else no errors, add "No errors detected" to notes column.    
    else:
        note = 'No errors detected'
        response_df.at[i, 'Notes'] = note


#save data frame to csv file.
response_df.to_csv('RS_partners_response.csv')    
