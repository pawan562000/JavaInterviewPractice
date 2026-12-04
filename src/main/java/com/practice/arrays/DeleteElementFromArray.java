package com.practice.arrays;

import java.util.*;
public class DeleteElementFromArray {
    public static void main(String args[]) {
    
    int arr[]={1,2,3,4,5};
    
    int newArray[] = new int[arr.length-1];
    int del = 4;
    int ind=0;
    for(int i=0;i<arr.length;i++)
    {
        if(arr[i]!=del)
        {
        newArray[ind++]=arr[i];
    }
    }
    System.out.println(Arrays.toString(newArray));
    }
}