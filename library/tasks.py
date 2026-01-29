from celery import shared_task
from .models import Loan
from django.core.mail import send_mail
from django.conf import settings
from datetime import datetime
@shared_task
def send_loan_notification(loan_id):
    try:
        loan = Loan.objects.get(id=loan_id)
        member_email = loan.member.user.email
        book_title = loan.book.title
        send_mail(
            subject='Book Loaned Successfully',
            message=f'Hello {loan.member.user.username},\n\nYou have successfully loaned "{book_title}".\nPlease return it by the due date.',
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[member_email],
            fail_silently=False,
        )
    except Loan.DoesNotExist:
        pass

@shared_task
def check_overdue_loans():
    today = datetime.now()
    loans = Loan.objects.filter(is_returned=False, past_due_date=today)

    for loan in loans:
        #send the late loan notification email
        send_overdue_loans_notification(loan.id)

# we can allow retrying in case a task fails
@shared_task(bind=True,max_retries=3)
def send_overdue_loans_notification(self,loan_id):
    loan = Loan.objects.get(pk=loan_id)
    member_email = loan.member.user.email
    try:
        #only send emails for overdue loans
        if loan.is_loan_overdue():
            send_mail(
                subject='Your Book Loan is Overdue',
                message=f'Hello {loan.member.user.username},\n\nYour book loan is overdue and should be returned ASAP to avoid a penalty.   "{book_title}".\nPlease return it by the due date.',
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[member_email],
                fail_silently=False,
            )
    except Exception as e:
        self.retry(exc=e)




