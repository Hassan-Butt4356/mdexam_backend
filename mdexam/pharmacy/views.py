from django.http import JsonResponse
from django.shortcuts import render
from django.views.decorators.csrf import csrf_exempt
import json
from .db import db
from django.contrib.auth import authenticate,login
from .validation_checks import (
    rx_validation,
    clinicId_Check,
    pharmacyId_Check,
    patient_doctorChecks,
)
from .models import Account
from rest_framework.decorators import api_view, permission_classes, authentication_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework_simplejwt.authentication import JWTAuthentication
from rest_framework_simplejwt.tokens import RefreshToken
from .forms import RegisterUser
from django.contrib.auth.hashers import make_password, check_password
from bson import ObjectId,json_util
from rest_framework.status import (
    HTTP_200_OK
)

@api_view(['GET'])
def home(request):
    return render(request,'pharmacy/home.html')

@csrf_exempt
def recieved_orders(request):
    if request.method == "POST":
        order=db['Recieved_Orders']
        account=db['Account']
        res_dict = json.loads(request.body)    
        if isinstance(res_dict, dict):
            pdChecks=patient_doctorChecks(res_dict)
            rx=rx_validation(res_dict)
            clinic_id=clinicId_Check(res_dict,order)
            pharmacyId=pharmacyId_Check(res_dict,account)
            if pdChecks and bool(all(rx))  and clinic_id and pharmacyId:
                order.insert_one(res_dict)
                return JsonResponse({"Response":"Working fine"})
            else: 
                return JsonResponse({"Response":"Data Required"})
        elif isinstance(res_dict, list):
            for item in res_dict:
                pdChecks=patient_doctorChecks(item)
                clinic_id=clinicId_Check(item,order)
                rx=rx_validation(item) 
                pharmacyId=pharmacyId_Check(item,account)
                if isinstance(item, dict) and pdChecks and clinic_id and pharmacyId:
                    rx = rx_validation(item)
                    print(bool(all(rx)))
                    if bool(all(rx)):
                        order.insert_one(item)
                    else:
                        return JsonResponse({"Response": "Data Required"})
                else:
                    return JsonResponse({"Response": "Data Required"})
        
        return JsonResponse({"Response": "Data saved successfully"})

def get_tokens_for_user(user):
    refresh = RefreshToken.for_user(user)

    return {
        'refresh': str(refresh),
        'access': str(refresh.access_token),
    }

@csrf_exempt
def createAccount(request):
    if request.method=='POST':
        fName=request.POST.get('first_name')
        lName=request.POST.get('last_name')
        uName=request.POST.get('username')
        email=request.POST.get('email')
        pharmacyId=request.POST.get('pharmacyId')
        accessLevel=request.POST.get('accessLevel')
        password1=request.POST.get('password1')
        password2=request.POST.get('password2')
        if password1==password2:
            password=make_password(password1)
            user=Account(first_name=fName, last_name=lName, email=email,
                          username=uName, pharmacyId=pharmacyId, accessLevel=accessLevel,password=password)
            user.save()
            # data=get_tokens_for_user(user)
            # return JsonResponse({"Response":f"refresh_token : {data['refresh']}  access_token : {data['access']}"})
            return JsonResponse({"Response":"User Registered Successfully"})
        return JsonResponse({"Response":"Something Went Wrong"})

@csrf_exempt
def userlogin(request):
    if request.method=='POST':
        uName=request.POST.get('username')
        password=request.POST.get('password')
        user=authenticate(username=uName,password=password)
        if user is not None:
            login(request,user)
            data=get_tokens_for_user(user)
            return JsonResponse({"Response":f"refresh_token : {data['refresh']}  access_token : {data['access']}"})
        return JsonResponse({"Response":"Wrong Username/Password"})

@api_view(['POST'])
@permission_classes((IsAuthenticated, ))
@authentication_classes((JWTAuthentication,))
@csrf_exempt
def userChangePassword(request):
    user=request.user
    user=Account.objects.get(username=user)
    if request.method=='POST':
        old_password=request.POST.get('oldpassword')
        if check_password(old_password,user.password):
            password = request.POST.get('password')
            password2 = request.POST.get('password2')
            if password==password2:
                user.set_password(password)
                user.save()
                return  JsonResponse({"Response":"Password Changed Successfully"})
            return JsonResponse({"Response":"Passwords Must Match"})
        return JsonResponse({"Response":"Old Password Must be correct"})
    

@csrf_exempt
def patientAdd(request):
    patients=db['patient']
    if request.method=='POST':
        res_data=json.loads(request.body)
        res_data['externalID']=""
        patient_id=patients.insert_one(res_data).inserted_id
        pattient_externalId=patients.update_one({'_id':patient_id},{'$set':{'externalID':patient_id}})
    # "externalID": "5e1d1912671e875f8b6c7c31",

        print(patient_id)

        return JsonResponse({"Response":"Data saved successFully "})

def getPatient(request):
    patients=db['patient']
    res_data=json.loads(request.body)
    # print(len(res_data['externalID']))
    patient=patients.find_one({'externalID':ObjectId(res_data['externalID'])})
    if patient:
        print(patient)
        return JsonResponse({"Response":"Record Found","patient":json.loads(json_util.dumps(patient))})
    else:
        return JsonResponse({"Response":"Data not present"})

@csrf_exempt
def deletePatient(request):
    patients=db['patient']
    if request.method=='DELETE':
        res_data=json.loads(request.body)
        # print(len(res_data['externalID']))
        patient=patients.find_one({'externalID':ObjectId(res_data['externalID'])})
        print(patient)
        if patient:
            patients.delete_one(patient)
            return JsonResponse({"Response":"Record Deleted"})
        else:
            return JsonResponse({"Response":"Data not present"})

@csrf_exempt
def patientUpdate(request):
    patients=db['patient']
    if request.method=='PUT':
        res_data=json.loads(request.body)
        external_id=ObjectId(res_data.pop('externalID'))
        print(external_id)
        updatePatient=patients.find_one({'externalID':external_id})
        if updatePatient:
            print(updatePatient)
            patient=patients.update_one({'externalID':external_id},{"$set":{**res_data}})
            return JsonResponse({"Response":"Patient Updated SuccessFully "})
        else:
            res_data['_id']=external_id
            res_data['externalID']=external_id
            patient=patients.insert_one(res_data).inserted_id
            print(patient)
            return JsonResponse({"Response":"Patient Not Found, So inserted New One "})


# lots chemicals

@csrf_exempt
def chemicals(request):
    chemical=db['Chemicals']

    if request.method=='POST':
        res_data=json.loads(request.body)
        chemical_id=chemical.insert_one(res_data).inserted_id
        print(chemical_id)
        return JsonResponse({"Response":"Chemical Inserted Successfully "})


def getChemicals(request):
    chemical=db['Chemicals']
    data=chemical.find({})
    return JsonResponse({"Response":"Success ","data":list(data)})


def getChemical(request):
    chemical=db['Chemicals']
    res_data=json.loads(request.body)
    data=chemical.find_one({'_id':res_data['_id']})
    print(data)
    if data:
        return JsonResponse({"Response":"Record Deleted",'Chemical':data})
    else:
        return JsonResponse({"Response":"Data not present"})

@csrf_exempt
def deleteChemical(request):
    chemical=db['Chemicals']
    if request.method=='DELETE':
        res_data=json.loads(request.body)
        data=chemical.find_one({'_id':res_data['_id']})
        print(data)
        if data:
            chemical.delete_one(data)
            return JsonResponse({"Response":"Record Deleted"})
        else:
            return JsonResponse({"Response":"Data not present"})

@csrf_exempt
def updateChemical(request):
    chemical=db['Chemicals']
    if request.method=='PUT':
        res_data=json.loads(request.body)
        print(res_data['_id'])
        print(res_data)
        data=chemical.find_one({'_id':res_data['_id']},{'_id':0})
        print(data)
        if data:
            chemical.update_one({'_id':res_data['_id']},{"$set":res_data})
            data=chemical.find_one({'_id':res_data['_id']},{'_id':0})
            print(data)
            return JsonResponse({"Response":"Updated Successfully"})
        else:
            return JsonResponse({"Response":"Data not Found"})


@csrf_exempt
def catalogLots(request):
    chemicals=db['Chemicals']
    records=db['CatalogLots']
    if request.method=='POST':
        res_data=json.loads(request.body)
        catalog_id=records.insert_one(res_data).inserted_id
        chemical_id=res_data['ingredients'][0]['lotId']
        chemical=chemicals.find_one({'_id':chemical_id})
        print(chemical)
        print(catalog_id)
        return JsonResponse({"Response":"Data saved successFully ","data":res_data})

def getcatalogLot(request):
    chemicals=db['Chemicals']
    records=db['CatalogLots']
    res_data=json.loads(request.body)
    catalog=records.find_one(res_data['_id'])
    if catalog:

        return JsonResponse({"Response":"Data saved successFully ","data":catalog})
    return JsonResponse({"Response":"Something Went wrong"})

def getcatalogLots(request):
    records=db['CatalogLots']
    catalogs=records.find({})
    return JsonResponse({"Response":"Data saved successFully ","data":list(catalogs)})

@csrf_exempt
def updatecatalogLot(request):
    chemicals=db['Chemicals']
    records=db['CatalogLots']
    if request.method=='PUT':
        res_data=json.loads(request.body)
        catalog=records.find_one(res_data['_id'])
        if catalog:
            records.update_one({"_id":res_data['_id']},{"$set":res_data})
            catalog=records.find_one(res_data['_id'])
            chemical_id=catalog['ingredients'][0]['lotId']
            chemical=chemicals.find_one({'_id':chemical_id})
            return JsonResponse({"Response":"Data saved successFully ","data":catalog,"chemical":chemical})
        return JsonResponse({"Response":"Something Went wrong"})

@csrf_exempt
def deletecatalogLot(request):
    records=db['CatalogLots']
    if request.method=='DELETE':
        res_data=json.loads(request.body)
        catalog=records.find_one({"_id":res_data['_id']})
        print(catalog)
        if catalog:
            records.delete_one(catalog)
            return JsonResponse({"Response":"Catalog Deleted SuccessFully "})
        return JsonResponse({"Response":"Data not Found"})


def stateLicensureData(res_data):
    id=res_data.get('_id')
    name=res_data.get('name')
    address=res_data.get('address')
    phone=res_data.get('phone')
    email=res_data.get('email')
    licenseStates=res_data.get('licenseStates')
    data={'_id':id,'name':name,'address':address,'phone':phone,'email':email,'licenseStates':licenseStates}
    return data

@csrf_exempt
def stateLicensure(request):
    state=db['StateLicensure']
    if request.method=='POST':
        res_data=json.loads(request.body)
        data=stateLicensureData(res_data)
        state_id=state.insert_one(data).inserted_id
        print(res_data)
        print(state_id)
        return JsonResponse({"Response":"Data saved successFully ","data":res_data})


def getstateLicensures(request):
    state=db['StateLicensure']
    res_data=state.find({})
    return JsonResponse({"Response":"Data saved successFully ","data":list(res_data)})
    

def getstateLicensure(request):
    state=db['StateLicensure']
    res_data=json.loads(request.body)
    data=state.find_one({'_id':res_data['_id']})
    if data:
        return JsonResponse({"Response":"Data saved successFully ","data":data})
    return JsonResponse({"Response":"Data Not Found"})


@csrf_exempt
def updatestateLicensure(request):
    state=db['StateLicensure']
    if request.method=='PUT':
        res_data=json.loads(request.body)        
        data=state.find_one({'_id':res_data['_id']})
        if data:
            state.update_one({'_id':res_data['_id']},{"$set":res_data})
            data=state.find_one({'_id':res_data['_id']})
            return JsonResponse({"Response":"Data saved successFully ","data":data})
        return JsonResponse({"Response":"Data Not Found"})
    
@csrf_exempt
def deletestateLicensure(request):
    state=db['StateLicensure']
    if request.method=='DELETE':
        res_data=json.loads(request.body)
        data=state.find_one({'_id':res_data['_id']})
        if data:
            state.delete_one(data)
            return JsonResponse({"Response":"Data Deleted successFully "})
        return JsonResponse({"Response":"Data Not Found"})
