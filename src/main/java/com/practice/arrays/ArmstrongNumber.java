package com.practice.arrays;

public class ArmstrongNumber {
    public static void main(String args[]) {
     
     int n=153;
     int org=n;
     int sum=0;
     int l;
     while(n>0)
     {
        l = n%10;  // return last digit
         sum+=l*l*l;
         n=n/10; // remove last digit
         
     }
     if(sum==org)
     {
         System.out.println("armstrong");
         
     }
     else
     {
         System.out.println("not");
     }
    }
}