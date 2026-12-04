from django.shortcuts import render,redirect,get_object_or_404
from django.template.response import TemplateResponse as render
from django.template.response import TemplateResponse as render
from django.template.response import TemplateResponse as render
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import VisaRequirement,VisaApplication,VisaStatusHistory
from .forms import VisaApplicationForm,VisaDocumentForm
def index(request):return render(request,'catalog/list.html',{'title':'Visa assistance','subtitle':'Understand document requirements and submit an application for review.','items':VisaRequirement.objects.order_by('country'),'kind':'visa'})
@login_required
def apply(request):
 form=VisaApplicationForm(request.POST or None)
 if request.method=='POST' and form.is_valid():
  obj=form.save(commit=False);obj.user=request.user;obj.save();VisaStatusHistory.objects.create(application=obj,status=obj.status,note='Application submitted by traveller.');messages.success(request,'Visa application submitted for review.');return redirect('visa_detail',pk=obj.pk)
 return render(request,'core/form.html',{'form':form,'title':'Apply for visa support','subtitle':'Your details will be reviewed by our operations team.','button':'Submit application'})
@login_required
def detail(request,pk):
 application=get_object_or_404(VisaApplication.objects.select_related('requirement').prefetch_related('documents','history'),pk=pk,user=request.user)
 form=VisaDocumentForm(request.POST or None,request.FILES or None)
 if request.method=='POST' and form.is_valid():
  doc=form.save(commit=False);doc.application=application;doc.save();messages.success(request,'Document uploaded.');return redirect('visa_detail',pk=pk)
 return render(request,'visas/detail.html',{'application':application,'form':form})


@login_required
def download(request, name):
    from django.http import FileResponse, Http404
    from .models import VisaDocument
    from pathlib import Path

    documents = VisaDocument.objects.filter(file=name)
    if not request.user.is_superuser and not request.user.groups.filter(name='Visa Support Manager').exists():
        documents = documents.filter(application__user=request.user)
    document = get_object_or_404(documents)
    try:
        stream = document.file.open('rb')
    except FileNotFoundError as error:
        raise Http404 from error
    response = FileResponse(stream, as_attachment=True, filename=Path(name).name)
    response['Cache-Control'] = 'private, no-store'
    return response
