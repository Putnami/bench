import { Type } from 'class-transformer';
import {
  IsArray,
  IsBoolean,
  IsInt,
  IsOptional,
  IsString,
  Max,
  Min,
  ValidateBy,
  type ValidationOptions,
} from 'class-validator';

/**
 * A string of min to max characters, counted as Unicode code points (api/SPEC.md). class-validator's
 * `Length` counts a character and the variation selector after it (U+FE0E, U+FE0F) as one, so a title of
 * 201 code points could pass it: this is a custom decorator, as class-validator's guide shows.
 */
function CodePointLength(min: number, max: number, options?: ValidationOptions): PropertyDecorator {
  return ValidateBy(
    {
      name: 'codePointLength',
      constraints: [min, max],
      validator: {
        validate: (value: unknown) => {
          if (typeof value !== 'string') return false;
          const length = [...value].length;
          return length >= min && length <= max;
        },
        defaultMessage: () => `$property must be ${min} to ${max} characters`,
      },
    },
    options,
  );
}

export class CreateTaskDto {
  @IsString()
  @CodePointLength(1, 200)
  title: string;

  @IsOptional()
  @IsBoolean()
  done?: boolean;
}

export class UpdateTaskDto {
  @IsOptional()
  @IsString()
  @CodePointLength(1, 200)
  title?: string;

  @IsOptional()
  @IsBoolean()
  done?: boolean;
}

export class ListTasksQuery {
  @IsOptional()
  @Type(() => Number)
  @IsInt()
  @Min(1)
  @Max(100)
  limit: number = 20;
}

export class CheckTasksDto {
  @IsArray()
  items: unknown[];
}

export interface Task {
  id: string;
  title: string;
  done: boolean;
  createdAt: string;
}
