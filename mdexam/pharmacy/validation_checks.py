def rx_validation(res_dict):
    results = []
    if len(res_dict['rx']) == 1:
        if res_dict['rx'][0]['sig'] and res_dict['rx'][0]['drugQty'] and res_dict['rx'][0]['qtyUnit'] and res_dict['rx'][0]['dateWritten'] and res_dict['rx'][0]['daysSupply']:
            results.append(True)
        else:
            results.append(False)
    else:
        for i in range(len(res_dict['rx'])):
            if res_dict['rx'][i]['sig'] and res_dict['rx'][i]['drugQty'] and res_dict['rx'][i]['qtyUnit'] and res_dict['rx'][i]['dateWritten'] and res_dict['rx'][i]['daysSupply']:
                results.append(True)
            else:
                results.append(False)
    return results

def clinicId_Check(data,collection):
    clinic= data['metadata']['clinicId']
    c_data=collection.find({})
    if clinic:
        for data in c_data:
            if data['metadata']['clinicId']==clinic:
                return True
        return False
    return False


def pharmacyId_Check(data,collection):
    pharmacyId=data['metadata']['pharmacyNCPDPID']
    if pharmacyId:
        status=collection.find_one({'pharmacyId':pharmacyId})
        if status:
            return True
        return False
    return False



def patient_doctorChecks(data):
    # clinic  = data['metadata']['clinicId']
    patient_fname=data['patient']['firstName']
    patient_lname=data['patient']['lastName']
    patient_dob=data['patient']['dob']
    dfname=data['doctor']['firstName']
    dlname=data['doctor']['lastName']
    dstate=data['doctor']['state']
    dstateLicense=data['doctor']['stateLicense']
    dnpi=data['doctor']['npi']
    if patient_fname and patient_lname and patient_dob and dfname and dlname  and dstate and dstateLicense and dnpi:
        return True
    else:
        return False
