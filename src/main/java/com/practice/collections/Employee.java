package com.practice.collections;

import java.util.Objects;

public class Employee {

    private int id;
    private String name;
    private int salary;

    Employee()
    {}

    Employee(int id , String name,int salary)
    {
        this.id=id;
        this.name=name;
        this.salary=salary;
    }

    public int getId()
    {
        return this.id;
    }

    public void setId(int id){
    this.id=id;
    }

    public String getName()
    {
        return name;
    }

    public void setName(String name)
    {
        this.name=name;
    }

    public int getSalary()
    {
        return salary;
    }
    public void setSalary(int salary)
    {
        this.salary=salary;
    }


    @Override
    public String toString()
    {
        return "[ "+id+", " + name +", "+  salary + " ]" ;
     }

     @Override
     public int hashCode()
     {
        return Objects.hash(this.id);
     }

     @Override
     public boolean equals(Object o)
     {
        Employee e = (Employee)o;
        return id == e.id;
     }
}
