package com.practice.arrays;

public class LongestSubarrayWithSum {
    public static void main(String args[]) {
    int arr[]= {2, 3, 5, 1, 9};
    int sum=10;
    int len=0;
    for(int i=0;i<arr.length;i++)
    {
        int s=0;
        for(int j=i;j<arr.length;j++)
        {
           // int s=0;
            // for(int k=i;k<=j;k++)
            // {
            //     s+=arr[k];
               
            // }
            s+=arr[j];
             if(s==sum)
                {
                    len = Math.max(len,j-i+1);
                }
        }
    }
    System.out.println(len);
    }
}